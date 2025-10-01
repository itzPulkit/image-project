"""
Steps 6-10: Complete Leak Detection Pipeline
Matching, Multi-signal Verification, Risk Scoring, Reporting, and Monitoring
"""

import asyncio
import logging
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
import json
import math
import numpy as np
from enum import Enum

from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk level enumeration"""
    CRITICAL = "Critical"
    HIGH = "High"
    NORMAL = "Normal"
    INFO = "Info"


@dataclass
class MatchSignal:
    """Individual signal/evidence for a match"""
    signal_type: str  # 'face', 'clip', 'hash', 'ocr', 'metadata'
    confidence: float
    value: Any
    weight: float = 1.0


@dataclass
class LeakMatch:
    """A potential image leak with all evidence"""
    image_id: int
    user_id: str
    source_url: str
    platform: str
    confidence_score: float
    risk_level: RiskLevel
    
    # Evidence signals
    signals: List[MatchSignal] = field(default_factory=list)
    
    # Metadata
    found_at: datetime = field(default_factory=datetime.now)
    thumbnail_url: Optional[str] = None
    context_text: Optional[str] = None
    page_text: Optional[str] = None
    
    # Verification status
    verified: bool = False
    false_positive: bool = False


@dataclass
class ScanJob:
    """Scan job configuration and status"""
    job_id: str
    user_id: str
    status: str  # 'pending', 'running', 'completed', 'failed'
    platforms: List[str]
    continuous_monitoring: bool = False
    
    # Progress tracking
    total_images_found: int = 0
    images_processed: int = 0
    matches_found: int = 0
    
    # Timing
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Results
    matches: List[LeakMatch] = field(default_factory=list)
    
    def get_progress(self) -> float:
        """Get scan progress as percentage"""
        if self.total_images_found == 0:
            return 0.0
        return (self.images_processed / self.total_images_found) * 100


class MatchingEngine:
    """Core matching engine using multiple signals"""
    
    def __init__(self, vector_index_service, feature_extraction_service):
        self.vector_index = vector_index_service
        self.feature_extractor = feature_extraction_service
        
        # Configurable thresholds
        self.thresholds = {
            'face_similarity': 0.6,
            'clip_similarity': 0.7,
            'hash_distance': 8,
            'ocr_similarity': 0.8,
            'metadata_match': 0.9
        }
        
        # Signal weights for risk scoring
        self.signal_weights = {
            'face_match': 0.5,
            'clip_match': 0.2,
            'hash_match': 0.15,
            'ocr_match': 0.1,
            'metadata_match': 0.05
        }
    
    async def find_matches(
        self, 
        candidate_image_content: bytes,
        candidate_url: str,
        platform: str,
        user_id: str
    ) -> List[LeakMatch]:
        """Find matches for a candidate image using multiple signals"""
        
        matches = []
        
        try:
            # Convert image content to numpy array for processing
            import cv2
            nparr = np.frombuffer(candidate_image_content, np.uint8)
            candidate_image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if candidate_image is None:
                logger.warning(f"Could not decode image from {candidate_url}")
                return matches
            
            # Extract features from candidate image
            features = await self.feature_extractor.extract_all_features(candidate_image, candidate_url)
            
            # Search for matches using different methods
            face_matches = await self._find_face_matches(features, user_id)
            clip_matches = await self._find_clip_matches(features, user_id)
            hash_matches = await self._find_hash_matches(features, user_id)
            
            # Combine and verify matches
            all_potential_matches = {}
            
            # Collect face matches
            for match in face_matches:
                key = (match.image_id, match.user_id)
                if key not in all_potential_matches:
                    all_potential_matches[key] = LeakMatch(
                        image_id=match.image_id,
                        user_id=match.user_id,
                        source_url=candidate_url,
                        platform=platform,
                        confidence_score=0.0,
                        risk_level=RiskLevel.INFO
                    )
                
                all_potential_matches[key].signals.append(MatchSignal(
                    signal_type='face_match',
                    confidence=match.similarity_score,
                    value=match.similarity_score,
                    weight=self.signal_weights['face_match']
                ))
            
            # Collect CLIP matches
            for match in clip_matches:
                key = (match.image_id, match.user_id)
                if key not in all_potential_matches:
                    all_potential_matches[key] = LeakMatch(
                        image_id=match.image_id,
                        user_id=match.user_id,
                        source_url=candidate_url,
                        platform=platform,
                        confidence_score=0.0,
                        risk_level=RiskLevel.INFO
                    )
                
                all_potential_matches[key].signals.append(MatchSignal(
                    signal_type='clip_match',
                    confidence=match.similarity_score,
                    value=match.similarity_score,
                    weight=self.signal_weights['clip_match']
                ))
            
            # Collect hash matches
            for match in hash_matches:
                key = (match.image_id, match.user_id)
                if key not in all_potential_matches:
                    all_potential_matches[key] = LeakMatch(
                        image_id=match.image_id,
                        user_id=match.user_id,
                        source_url=candidate_url,
                        platform=platform,
                        confidence_score=0.0,
                        risk_level=RiskLevel.INFO
                    )
                
                all_potential_matches[key].signals.append(MatchSignal(
                    signal_type='hash_match',
                    confidence=match.similarity_score,
                    value=match.distance,
                    weight=self.signal_weights['hash_match']
                ))
            
            # Apply multi-signal verification and risk scoring
            for match in all_potential_matches.values():
                verified_match = await self._verify_match(match, features)
                if verified_match:
                    matches.append(verified_match)
            
        except Exception as e:
            logger.error(f"Error finding matches for {candidate_url}: {str(e)}")
        
        return matches
    
    async def _find_face_matches(self, features, user_id: str):
        """Find face matches using face embeddings"""
        matches = []
        
        if features.face_embeddings:
            for embedding in features.face_embeddings:
                face_matches = await self.vector_index.search_similar_faces(
                    embedding,
                    top_k=10,
                    similarity_threshold=self.thresholds['face_similarity'],
                    user_filter=None  # Don't filter by user - we want to find their images on other platforms
                )
                matches.extend(face_matches)
        
        return matches
    
    async def _find_clip_matches(self, features, user_id: str):
        """Find semantic matches using CLIP embeddings"""
        matches = []
        
        if features.clip_embedding is not None:
            clip_matches = await self.vector_index.search_similar_images(
                features.clip_embedding,
                top_k=10,
                similarity_threshold=self.thresholds['clip_similarity'],
                user_filter=None
            )
            matches.extend(clip_matches)
        
        return matches
    
    async def _find_hash_matches(self, features, user_id: str):
        """Find perceptual hash matches"""
        matches = []
        
        if features.perceptual_hashes:
            hash_matches = await self.vector_index.search_by_perceptual_hash(
                features.perceptual_hashes,
                max_distance=self.thresholds['hash_distance'],
                user_filter=None
            )
            matches.extend(hash_matches)
        
        return matches
    
    async def _verify_match(self, match: LeakMatch, candidate_features) -> Optional[LeakMatch]:
        """Apply multi-signal verification to reduce false positives"""
        
        # Calculate composite confidence score
        total_weighted_confidence = 0.0
        total_weight = 0.0
        signal_count = len(match.signals)
        
        for signal in match.signals:
            weighted_confidence = signal.confidence * signal.weight
            total_weighted_confidence += weighted_confidence
            total_weight += signal.weight
        
        # Base confidence from signals
        if total_weight > 0:
            match.confidence_score = total_weighted_confidence / total_weight
        else:
            match.confidence_score = 0.0
        
        # Bonus for multiple signals (multi-signal verification)
        if signal_count > 1:
            # Logarithmic bonus for multiple signals
            signal_bonus = 0.2 * math.log(signal_count) / math.log(len(self.signal_weights))
            match.confidence_score = min(1.0, match.confidence_score + signal_bonus)
        
        # Platform weight adjustment
        platform_weights = {
            'adult_content': 1.0,
            'social_media': 0.8,
            'forum': 0.7,
            'image_board': 0.9,
            'reddit': 0.6,
            'youtube': 0.5,
            'default': 0.7
        }
        
        platform_weight = platform_weights.get(match.platform, platform_weights['default'])
        match.confidence_score *= platform_weight
        
        # Assign risk level based on final confidence
        match.risk_level = self._calculate_risk_level(match.confidence_score, signal_count)
        
        # Only return matches above minimum threshold
        if match.confidence_score >= 0.3:
            match.verified = True
            return match
        
        return None
    
    def _calculate_risk_level(self, confidence_score: float, signal_count: int) -> RiskLevel:
        """Calculate risk level based on confidence and signal count"""
        
        # Adjust thresholds based on signal count
        if signal_count >= 3:
            # Multiple signals - lower thresholds
            if confidence_score >= 0.65:
                return RiskLevel.CRITICAL
            elif confidence_score >= 0.45:
                return RiskLevel.HIGH
            elif confidence_score >= 0.25:
                return RiskLevel.NORMAL
            else:
                return RiskLevel.INFO
        else:
            # Single or double signals - higher thresholds
            if confidence_score >= 0.75:
                return RiskLevel.CRITICAL
            elif confidence_score >= 0.55:
                return RiskLevel.HIGH
            elif confidence_score >= 0.35:
                return RiskLevel.NORMAL
            else:
                return RiskLevel.INFO


class ReportingService:
    """Service for generating removal reports and evidence packages"""
    
    def __init__(self):
        self.reports_path = Path("assets/reports")
        self.reports_path.mkdir(parents=True, exist_ok=True)
    
    async def generate_removal_report(
        self, 
        user_id: str, 
        matches: List[LeakMatch],
        user_contact_info: Optional[Dict[str, str]] = None
    ) -> Dict[str, str]:
        """Generate comprehensive removal report with evidence"""
        
        report_id = f"report_{user_id}_{int(datetime.now().timestamp())}"
        
        # Group matches by platform
        platform_groups = {}
        for match in matches:
            if match.platform not in platform_groups:
                platform_groups[match.platform] = []
            platform_groups[match.platform].append(match)
        
        # Generate platform-specific removal requests
        removal_requests = {}
        
        for platform, platform_matches in platform_groups.items():
            template = self._get_removal_template(platform)
            filled_template = self._fill_removal_template(
                template, 
                platform_matches, 
                user_contact_info
            )
            
            # Save platform-specific request
            request_file = self.reports_path / f"{report_id}_{platform}_removal_request.txt"
            with open(request_file, 'w', encoding='utf-8') as f:
                f.write(filled_template)
            
            removal_requests[platform] = str(request_file)
        
        # Generate PDF evidence package
        pdf_path = await self._generate_evidence_pdf(report_id, matches, user_contact_info)
        
        # Generate summary JSON
        summary = {
            'report_id': report_id,
            'user_id': user_id,
            'generated_at': datetime.now().isoformat(),
            'total_matches': len(matches),
            'platforms_affected': list(platform_groups.keys()),
            'risk_breakdown': self._calculate_risk_breakdown(matches),
            'removal_requests': removal_requests,
            'evidence_package': str(pdf_path)
        }
        
        summary_file = self.reports_path / f"{report_id}_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        return {
            'report_id': report_id,
            'summary_file': str(summary_file),
            'pdf_evidence': str(pdf_path),
            'removal_requests': removal_requests
        }
    
    def _get_removal_template(self, platform: str) -> str:
        """Get platform-specific removal request template"""
        
        templates = {
            'reddit': """
Subject: DMCA Takedown Request - Unauthorized Image Distribution

To Whom It May Concern,

I am writing to request the removal of copyrighted images that have been posted without my permission on your platform.

Infringing Content:
{match_details}

I am the copyright owner of these images and did not authorize their distribution. I request immediate removal under the Digital Millennium Copyright Act.

Contact Information:
{contact_info}

I have a good faith belief that the use of the copyrighted material is not authorized by the copyright owner, its agent, or the law.

The information in this notice is accurate, and under penalty of perjury, I am the owner of the exclusive right that is allegedly infringed.

Sincerely,
{user_name}
""",
            'default': """
Subject: Unauthorized Image Removal Request

Dear Platform Administrator,

I am requesting the removal of images that belong to me and have been posted without authorization.

Infringing URLs:
{match_details}

These images are my private property and I did not consent to their distribution on your platform.

Contact Information:
{contact_info}

Please remove these images promptly and confirm the removal.

Thank you,
{user_name}
"""
        }
        
        return templates.get(platform, templates['default'])
    
    def _fill_removal_template(
        self, 
        template: str, 
        matches: List[LeakMatch], 
        contact_info: Optional[Dict[str, str]]
    ) -> str:
        """Fill removal template with specific match details"""
        
        # Build match details
        match_details = []
        for i, match in enumerate(matches, 1):
            details = f"{i}. URL: {match.source_url}\n"
            details += f"   Platform: {match.platform}\n"
            details += f"   Risk Level: {match.risk_level.value}\n"
            details += f"   Confidence: {match.confidence_score:.2%}\n"
            details += f"   Found: {match.found_at.strftime('%Y-%m-%d %H:%M UTC')}\n"
            match_details.append(details)
        
        # Build contact info
        contact_str = ""
        if contact_info:
            for key, value in contact_info.items():
                contact_str += f"{key.title()}: {value}\n"
        
        # Fill template
        filled = template.format(
            match_details="\n".join(match_details),
            contact_info=contact_str,
            user_name=contact_info.get('name', 'Image Owner') if contact_info else 'Image Owner'
        )
        
        return filled
    
    async def _generate_evidence_pdf(
        self, 
        report_id: str, 
        matches: List[LeakMatch], 
        contact_info: Optional[Dict[str, str]]
    ) -> Path:
        """Generate PDF evidence package"""
        
        pdf_path = self.reports_path / f"{report_id}_evidence.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title = Paragraph("Image Leak Detection Report", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Report metadata
        meta_data = [
            ['Report ID:', report_id],
            ['Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')],
            ['Total Matches:', str(len(matches))],
            ['Risk Breakdown:', self._format_risk_breakdown(matches)]
        ]
        
        meta_table = Table(meta_data)
        meta_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(meta_table)
        story.append(Spacer(1, 12))
        
        # Matches details
        story.append(Paragraph("Detected Matches", styles['Heading2']))
        
        for i, match in enumerate(matches, 1):
            match_data = [
                [f"Match #{i}", ""],
                ['URL:', match.source_url],
                ['Platform:', match.platform],
                ['Risk Level:', match.risk_level.value],
                ['Confidence:', f"{match.confidence_score:.1%}"],
                ['Found At:', match.found_at.strftime('%Y-%m-%d %H:%M UTC')],
                ['Signals:', str(len(match.signals))]
            ]
            
            match_table = Table(match_data, colWidths=[2*inch, 4*inch])
            match_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(match_table)
            story.append(Spacer(1, 6))
        
        # Build PDF
        doc.build(story)
        
        return pdf_path
    
    def _calculate_risk_breakdown(self, matches: List[LeakMatch]) -> Dict[str, int]:
        """Calculate breakdown of matches by risk level"""
        breakdown = {level.value: 0 for level in RiskLevel}
        
        for match in matches:
            breakdown[match.risk_level.value] += 1
        
        return breakdown
    
    def _format_risk_breakdown(self, matches: List[LeakMatch]) -> str:
        """Format risk breakdown for display"""
        breakdown = self._calculate_risk_breakdown(matches)
        return f"Critical: {breakdown['Critical']}, High: {breakdown['High']}, Normal: {breakdown['Normal']}, Info: {breakdown['Info']}"


class MonitoringService:
    """Service for continuous monitoring and scheduling"""
    
    def __init__(self, leak_detection_service):
        self.leak_detection = leak_detection_service
        self.active_monitors = {}
        self.monitor_schedules = {}
    
    async def setup_monitoring(
        self, 
        user_id: str, 
        platforms: List[str], 
        scan_interval_hours: int = 24
    ):
        """Set up continuous monitoring for a user"""
        
        monitor_id = f"monitor_{user_id}_{int(datetime.now().timestamp())}"
        
        self.monitor_schedules[monitor_id] = {
            'user_id': user_id,
            'platforms': platforms,
            'interval_hours': scan_interval_hours,
            'last_scan': None,
            'next_scan': datetime.now(),
            'active': True
        }
        
        logger.info(f"Set up monitoring {monitor_id} for user {user_id}")
        return monitor_id
    
    async def run_monitoring_cycle(self):
        """Run monitoring cycle - check all scheduled scans"""
        
        current_time = datetime.now()
        
        for monitor_id, schedule in self.monitor_schedules.items():
            if not schedule['active']:
                continue
            
            if current_time >= schedule['next_scan']:
                try:
                    logger.info(f"Starting scheduled scan for {monitor_id}")
                    
                    # Start scan
                    scan_job = await self.leak_detection.start_scan(
                        user_id=schedule['user_id'],
                        platforms=schedule['platforms'],
                        continuous_monitoring=True
                    )
                    
                    # Update schedule
                    schedule['last_scan'] = current_time
                    schedule['next_scan'] = current_time + timedelta(hours=schedule['interval_hours'])
                    
                    logger.info(f"Scheduled scan {scan_job.job_id} started for {monitor_id}")
                    
                except Exception as e:
                    logger.error(f"Error running scheduled scan {monitor_id}: {str(e)}")
    
    async def get_monitoring_status(self, user_id: str) -> Dict[str, Any]:
        """Get monitoring status for a user"""
        
        user_monitors = {
            monitor_id: schedule 
            for monitor_id, schedule in self.monitor_schedules.items() 
            if schedule['user_id'] == user_id
        }
        
        return {
            'user_id': user_id,
            'active_monitors': len([s for s in user_monitors.values() if s['active']]),
            'monitors': user_monitors,
            'next_scan': min(
                [s['next_scan'] for s in user_monitors.values() if s['active']], 
                default=None
            )
        }
    
    async def stop_monitoring(self, user_id: str) -> int:
        """Stop all monitoring for a user"""
        
        stopped_count = 0
        for monitor_id, schedule in self.monitor_schedules.items():
            if schedule['user_id'] == user_id and schedule['active']:
                schedule['active'] = False
                stopped_count += 1
        
        return stopped_count


class LeakDetectionService:
    """Main service orchestrating the complete leak detection pipeline"""
    
    def __init__(self, vector_index_service, feature_extraction_service, crawling_service):
        self.vector_index = vector_index_service
        self.feature_extractor = feature_extraction_service
        self.crawler = crawling_service
        
        self.matching_engine = MatchingEngine(vector_index_service, feature_extraction_service)
        self.reporting_service = ReportingService()
        self.monitoring_service = MonitoringService(self)
        
        # Active scan jobs
        self.active_scans = {}
    
    async def start_scan(
        self, 
        user_id: str, 
        platforms: List[str] = None,
        continuous_monitoring: bool = False
    ) -> ScanJob:
        """Start a leak detection scan"""
        
        if platforms is None:
            platforms = ['reddit', 'youtube', 'public_forums']
        
        job_id = f"scan_{user_id}_{int(datetime.now().timestamp())}"
        
        scan_job = ScanJob(
            job_id=job_id,
            user_id=user_id,
            status='pending',
            platforms=platforms,
            continuous_monitoring=continuous_monitoring,
            started_at=datetime.now()
        )
        
        self.active_scans[job_id] = scan_job
        
        # Start scan in background
        asyncio.create_task(self._execute_scan(scan_job))
        
        return scan_job
    
    async def _execute_scan(self, scan_job: ScanJob):
        """Execute the actual scan"""
        
        try:
            scan_job.status = 'running'
            logger.info(f"Starting scan {scan_job.job_id} for user {scan_job.user_id}")
            
            # Get user's protected images for comparison
            user_images = await self.vector_index.get_user_images(scan_job.user_id)
            if not user_images:
                logger.warning(f"No protected images found for user {scan_job.user_id}")
                scan_job.status = 'completed'
                return
            
            # Crawl platforms for candidate images
            all_candidates = []
            async for candidate in self.crawler.search_across_platforms(
                search_query="",  # Generic search
                platforms=scan_job.platforms,
                max_results_per_platform=100
            ):
                all_candidates.append(candidate)
            
            scan_job.total_images_found = len(all_candidates)
            logger.info(f"Found {len(all_candidates)} candidate images to check")
            
            # Process each candidate image
            for i, candidate in enumerate(all_candidates):
                try:
                    # Download image content
                    candidate = await self.crawler.download_image_content(candidate)
                    
                    if candidate.image_content:
                        # Find matches
                        matches = await self.matching_engine.find_matches(
                            candidate.image_content,
                            candidate.url,
                            candidate.platform,
                            scan_job.user_id
                        )
                        
                        scan_job.matches.extend(matches)
                        scan_job.matches_found += len(matches)
                    
                    scan_job.images_processed += 1
                    
                    # Log progress
                    if scan_job.images_processed % 10 == 0:
                        progress = scan_job.get_progress()
                        logger.info(f"Scan {scan_job.job_id} progress: {progress:.1f}% ({scan_job.matches_found} matches found)")
                
                except Exception as e:
                    logger.error(f"Error processing candidate {candidate.url}: {str(e)}")
            
            # Sort matches by risk level and confidence
            scan_job.matches.sort(
                key=lambda x: (x.risk_level.value, x.confidence_score), 
                reverse=True
            )
            
            scan_job.status = 'completed'
            scan_job.completed_at = datetime.now()
            
            logger.info(f"Completed scan {scan_job.job_id}: {scan_job.matches_found} matches found")
            
        except Exception as e:
            logger.error(f"Error executing scan {scan_job.job_id}: {str(e)}")
            scan_job.status = 'failed'
    
    async def get_scan_results(self, scan_id: str) -> Optional[ScanJob]:
        """Get scan results"""
        return self.active_scans.get(scan_id)
    
    async def generate_removal_report(self, user_id: str, match_urls: List[str]) -> Dict[str, str]:
        """Generate removal report for specific matches"""
        
        # Find matches by URLs
        selected_matches = []
        for scan_job in self.active_scans.values():
            if scan_job.user_id == user_id:
                for match in scan_job.matches:
                    if match.source_url in match_urls:
                        selected_matches.append(match)
        
        if not selected_matches:
            raise ValueError("No matches found for specified URLs")
        
        return await self.reporting_service.generate_removal_report(
            user_id, 
            selected_matches
        )


# Initialize singleton with dependencies
def create_leak_detection_service(vector_index_service, feature_extraction_service, crawling_service):
    return LeakDetectionService(vector_index_service, feature_extraction_service, crawling_service)