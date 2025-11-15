# 📹 Camera Troubleshooting Guide

If the camera is not working for face verification, follow these steps:

## 🔧 **Quick Fixes**

### 1. **Check Browser Permissions**
- **Chrome**: Click the camera icon in the address bar → "Allow"
- **Firefox**: Click the shield icon → "Turn off Blocking"
- **Edge**: Click the camera icon in the address bar → "Allow"

### 2. **Enable Camera in Browser Settings**
- **Chrome**: Settings → Privacy and Security → Site Settings → Camera → Allow
- **Firefox**: Settings → Privacy & Security → Permissions → Camera → Settings
- **Edge**: Settings → Site Permissions → Camera → Allow

### 3. **Use HTTPS or Localhost**
- Camera access requires secure context (HTTPS) or localhost
- ✅ **http://localhost:3000** works (secure context)
- ❌ **http://192.168.x.x:3000** might not work (not secure)

## 🚨 **Common Issues & Solutions**

### **Issue**: "Camera access denied"
**Solution**: 
1. Refresh the page (Ctrl+F5)
2. Click "Allow" when browser asks for camera permission
3. Check if another app is using the camera (Skype, Zoom, etc.)

### **Issue**: "No camera device found"
**Solution**:
1. Check if camera is connected (for external webcams)
2. Check Device Manager (Windows) - should show camera device
3. Try a different browser

### **Issue**: "Camera not supported on this device"
**Solution**:
1. Update your browser to the latest version
2. Try a different browser (Chrome recommended)
3. Check if you're using a very old computer

### **Issue**: Camera permission blocked previously
**Solution**:
1. Click the camera icon in address bar
2. Select "Always allow" for localhost:3000
3. Refresh the page

## 🛠️ **Advanced Troubleshooting**

### **Windows Camera Privacy Settings**:
1. Windows Settings → Privacy → Camera
2. Make sure "Allow apps to access your camera" is ON
3. Make sure "Allow desktop apps to access your camera" is ON

### **Chrome Specific**:
1. Go to `chrome://settings/content/camera`
2. Make sure camera is not blocked
3. Add `http://localhost:3000` to allowed sites

### **Firefox Specific**:
1. Type `about:permissions` in address bar
2. Find localhost:3000
3. Set Camera to "Allow"

## 🔍 **Browser Console Debug**

Open browser Developer Tools (F12) and check Console tab for errors:

**Good messages to see**:
- ✅ "Camera access granted"
- ✅ "Face API models loaded successfully"
- ✅ "Camera stream started"

**Error messages**:
- ❌ "NotAllowedError" = Permission denied
- ❌ "NotFoundError" = No camera found
- ❌ "NotSupportedError" = Browser doesn't support camera API

## 📱 **Testing on Different Devices**

### **Desktop/Laptop** (Recommended):
- ✅ Chrome, Firefox, Edge (latest versions)
- ✅ Built-in webcam or USB camera
- ✅ Windows 10/11, macOS, Linux

### **Mobile** (Limited support):
- ⚠️ Mobile browsers have limited camera API support
- ⚠️ Face-api.js might be slow on mobile
- 💡 Use desktop for best experience

## 🎯 **Quick Test**

To verify your camera works:
1. Open browser
2. Go to: https://www.onlinemictest.com/webcam-test/
3. If camera works there, the issue is with our app
4. If camera doesn't work there, it's a system/browser issue

## 📞 **Still Not Working?**

1. **Check browser console** (F12 → Console tab) for error messages
2. **Try different browser** (Chrome is most compatible)
3. **Restart browser** completely
4. **Restart computer** (if using built-in camera)
5. **Check if other apps** (Zoom, Skype) can access camera

## ⚡ **Quick Recovery Steps**

If nothing else works:

```bash
# 1. Clear browser data for localhost
# Chrome: Settings → Clear browsing data → Advanced → Site settings

# 2. Restart the development servers
cd C:\Users\Asus\Documents\image-project
.\start-servers.bat

# 3. Open in incognito/private mode
# This bypasses any cached permissions

# 4. Try different URL
http://127.0.0.1:3000 (instead of localhost:3000)
```

## 🎉 **Success Indicators**

You know it's working when you see:
- ✅ Camera feed appears in the video window
- ✅ "Start Face Verification" button is enabled (not grayed out)
- ✅ Console shows "Camera access granted"
- ✅ No red error messages