#!/usr/bin/env python3
import os, re, sys, json

ASSETS = "app/src/main/assets"
RES = "app/src/main/res"
JAVA = "app/src/main/java/com/staremover/app"
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(os.path.join(RES, "xml"), exist_ok=True)
os.makedirs(os.path.join(RES, "drawable"), exist_ok=True)
os.makedirs(os.path.join(RES, "values"), exist_ok=True)
os.makedirs(os.path.join(RES, "values-v31"), exist_ok=True)
os.makedirs(JAVA, exist_ok=True)

def find_file(names):
    for n in names:
        for p in [
            "/sdcard/Download/" + n,
            "/storage/emulated/0/Download/" + n,
            os.path.expanduser("~/storage/downloads/" + n),
        ]:
            if os.path.isfile(p) and os.path.getsize(p) > 1000:
                return p
    return None

img_src = find_file(["gemini-star-remover.html"])
vid_src = find_file(["gemini-star-remover-video.html"])
if not img_src or not vid_src:
    print("❌ Missing originals in /sdcard/Download:")
    print("   gemini-star-remover.html:", img_src)
    print("   gemini-star-remover-video.html:", vid_src)
    sys.exit(1)
print("✓ Image source:", img_src)
print("✓ Video source:", vid_src)

img_html = open(img_src, "r", encoding="utf-8", errors="ignore").read()
vid_html = open(vid_src, "r", encoding="utf-8", errors="ignore").read()

# ---------- Extract WM_B64 ----------
wm_block = "const SW_WM_B64 = null;"
m = re.search(r"const\s+WM_B64\s*=\s*\{[\s\S]*?\};", img_html)
if m:
    wm_block = m.group(0).replace("const WM_B64 =", "const SW_WM_B64 =", 1)
    print("✓ Extracted WM_B64 opacity maps")
else:
    print("! WM_B64 not found — using analytical fallback maps")

# ---------- Extract MB bundle from video source ----------
mb_js = ""
for sm in re.finditer(r"<script[^>]*>([\s\S]*?)</script>", vid_html, re.I):
    body = sm.group(1)
    if "var MB=" in body and len(body) > 5000:
        mb_js = body
        break
if mb_js:
    open(os.path.join(ASSETS, "mb.js"), "w", encoding="utf-8").write(mb_js)
    print("✓ Extracted Mediabunny bundle:", len(mb_js), "bytes")
else:
    print("! Mediabunny bundle not found — video legacy engine will be used")

# ============================================================
# Android resources: strings, styles, splash, shortcuts
# ============================================================
open(os.path.join(RES, "values", "strings.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">SW StarRemover</string>
    <string name="shortcut_image">Clean Image</string>
    <string name="shortcut_image_long">Remove Gemini star from an image</string>
    <string name="shortcut_video">Clean Video</string>
    <string name="shortcut_video_long">Remove Gemini star from a video</string>
</resources>
''')

open(os.path.join(RES, "values", "styles.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">@drawable/sw_splash</item>
        <item name="android:statusBarColor">#0a0b10</item>
        <item name="android:navigationBarColor">#0a0b10</item>
        <item name="android:colorAccent">#7c5cff</item>
    </style>
</resources>
''')

open(os.path.join(RES, "values-v31", "styles.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowSplashScreenBackground">#0a0b10</item>
        <item name="android:windowSplashScreenAnimatedIcon">@drawable/ic_sw_star</item>
        <item name="android:windowBackground">@drawable/sw_splash</item>
        <item name="android:statusBarColor">#0a0b10</item>
        <item name="android:navigationBarColor">#0a0b10</item>
        <item name="android:colorAccent">#7c5cff</item>
    </style>
</resources>
''')

open(os.path.join(RES, "drawable", "ic_sw_star.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="96dp" android:height="96dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFF"
        android:pathData="M12,1 C12.9,8 16,11.1 23,12 C16,12.9 12.9,16 12,23 C11.1,16 8,12.9 1,12 C8,11.1 11.1,8 12,1 Z"/>
</vector>
''')

open(os.path.join(RES, "drawable", "sw_splash_bg.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:angle="135" android:startColor="#7c5cff" android:endColor="#37b8ff" android:type="linear"/>
</shape>
''')

open(os.path.join(RES, "drawable", "sw_splash.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:drawable="@drawable/sw_splash_bg"/>
    <item android:gravity="center" android:width="120dp" android:height="120dp" android:drawable="@drawable/ic_sw_star"/>
</layer-list>
''')

open(os.path.join(RES, "xml", "shortcuts.xml"), "w").write('''<?xml version="1.0" encoding="utf-8"?>
<shortcuts xmlns:android="http://schemas.android.com/apk/res/android">
    <shortcut android:shortcutId="clean_image"
        android:enabled="true"
        android:shortcutShortLabel="@string/shortcut_image"
        android:shortcutLongLabel="@string/shortcut_image_long">
        <intent android:action="android.intent.action.MAIN"
            android:targetPackage="com.staremover.app"
            android:targetClass="com.staremover.app.MainActivity">
            <extra android:name="sw_action" android:value="image"/>
        </intent>
    </shortcut>
    <shortcut android:shortcutId="clean_video"
        android:enabled="true"
        android:shortcutShortLabel="@string/shortcut_video"
        android:shortcutLongLabel="@string/shortcut_video_long">
        <intent android:action="android.intent.action.MAIN"
            android:targetPackage="com.staremover.app"
            android:targetClass="com.staremover.app.MainActivity">
            <extra android:name="sw_action" android:value="video"/>
        </intent>
    </shortcut>
</shortcuts>
''')

# ============================================================
# AndroidManifest.xml
# ============================================================
open("app/src/main/AndroidManifest.xml", "w").write('''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28" />
    <application
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:supportsRtl="true"
        android:theme="@style/AppTheme"
        android:hardwareAccelerated="true">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTask"
            android:configChanges="orientation|screenSize|keyboardHidden|screenLayout"
            android:screenOrientation="portrait">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="image/*" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="video/*" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND_MULTIPLE" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="image/*" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND_MULTIPLE" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="video/*" />
            </intent-filter>

            <meta-data android:name="android.app.shortcuts" android:resource="@xml/shortcuts" />
        </activity>
    </application>
</manifest>
''')

# ============================================================
# MainActivity.java v2
# ============================================================
open(os.path.join(JAVA, "MainActivity.java"), "w").write(r'''package com.staremover.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.ContentValues;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.util.Log;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;

public class MainActivity extends AppCompatActivity {

    private static final int FILE_CHOOSER_REQUEST = 1001;
    private static final int PERMISSION_REQUEST   = 1002;
    private static final String TAG = "SWStarRemover";
    private static final String ASSET_HOST = "appassets.androidplatform.net";

    private WebView webView;
    private ValueCallback<Uri[]> fileCallback;

    static class SharedItem {
        String name, mime;
        File file;
        SharedItem(String n, String m, File f) { name = n; mime = m; file = f; }
    }
    private final ArrayList<SharedItem> shared = new ArrayList<>();
    private int sharedCounter = 0;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        setContentView(webView);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri != null && ASSET_HOST.equals(uri.getHost())) {
                    String path = uri.getPath();
                    if (path == null) path = "/index.html";

                    if (path.startsWith("/__shared/")) {
                        try {
                            int idx = Integer.parseInt(path.substring(10));
                            if (idx >= 0 && idx < shared.size()) {
                                SharedItem it = shared.get(idx);
                                InputStream is = new FileInputStream(it.file);
                                Map<String, String> h = new HashMap<>();
                                h.put("Access-Control-Allow-Origin", "*");
                                h.put("Cache-Control", "no-store");
                                return new WebResourceResponse(it.mime, null, 200, "OK", h, is);
                            }
                        } catch (Exception ignored) {}
                        Map<String, String> h = new HashMap<>();
                        h.put("Access-Control-Allow-Origin", "*");
                        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h,
                                new ByteArrayInputStream("Not found".getBytes()));
                    }

                    if (path.startsWith("/")) path = path.substring(1);
                    if (path.isEmpty()) path = "index.html";
                    try {
                        InputStream is = getAssets().open(path);
                        String mime = "application/octet-stream";
                        String enc = "utf-8";
                        if (path.endsWith(".html")) mime = "text/html";
                        else if (path.endsWith(".js")) mime = "application/javascript";
                        else if (path.endsWith(".css")) mime = "text/css";
                        else if (path.endsWith(".json")) mime = "application/json";
                        else if (path.endsWith(".png")) { mime = "image/png"; enc = null; }
                        else if (path.endsWith(".jpg") || path.endsWith(".jpeg")) { mime = "image/jpeg"; enc = null; }
                        else if (path.endsWith(".webp")) { mime = "image/webp"; enc = null; }
                        else if (path.endsWith(".svg")) mime = "image/svg+xml";
                        else if (path.endsWith(".wasm")) { mime = "application/wasm"; enc = null; }
                        else if (path.endsWith(".mp4")) { mime = "video/mp4"; enc = null; }
                        else if (path.endsWith(".webm")) { mime = "video/webm"; enc = null; }
                        Map<String, String> headers = new HashMap<>();
                        headers.put("Access-Control-Allow-Origin", "*");
                        headers.put("Cache-Control", "no-cache");
                        return new WebResourceResponse(mime, enc, 200, "OK", headers, is);
                    } catch (IOException e) {
                        return null;
                    }
                }
                return super.shouldInterceptRequest(view, request);
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (uri != null && ASSET_HOST.equals(uri.getHost())) return false;
                if (uri != null && "file".equals(uri.getScheme())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); } catch (Exception ignored) {}
                return true;
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                try {
                    Intent intent = params.createIntent();
                    if (params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) {
                        intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                    }
                    startActivityForResult(intent, FILE_CHOOSER_REQUEST);
                } catch (Exception e) {
                    try {
                        Intent fallback = new Intent(Intent.ACTION_GET_CONTENT);
                        fallback.addCategory(Intent.CATEGORY_OPENABLE);
                        fallback.setType("*/*");
                        fallback.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                        startActivityForResult(Intent.createChooser(fallback, "Choose file"),
                                FILE_CHOOSER_REQUEST);
                    } catch (Exception e2) {
                        fileCallback = null;
                        return false;
                    }
                }
                return true;
            }
        });

        webView.addJavascriptInterface(new WebBridge(), "Android");
        handleIntent(getIntent());
        webView.loadUrl("https://" + ASSET_HOST + "/index.html");

        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.WRITE_EXTERNAL_STORAGE)
                    != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(this,
                        new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE},
                        PERMISSION_REQUEST);
            }
        }
    }

    private void handleIntent(Intent intent) {
        if (intent == null) return;
        String action = intent.getAction();
        if (Intent.ACTION_SEND.equals(action)) {
            Uri u = intent.getParcelableExtra(Intent.EXTRA_STREAM);
            if (u != null) addSharedUri(u, intent.getType());
        } else if (Intent.ACTION_SEND_MULTIPLE.equals(action)) {
            ArrayList<Uri> list = intent.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
            if (list != null) for (Uri u : list) addSharedUri(u, intent.getType());
        }
    }

    private void addSharedUri(Uri uri, String mime) {
        try {
            String name = uri.getLastPathSegment();
            if (name == null || name.isEmpty()) name = "shared_" + sharedCounter;
            name = name.replace('/', '_');
            File f = new File(getCacheDir(), "shared_" + (sharedCounter++) + "_" + name);
            InputStream in = getContentResolver().openInputStream(uri);
            if (in == null) return;
            FileOutputStream out = new FileOutputStream(f);
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            in.close();
            out.close();
            String mt = mime;
            if (mt == null || mt.isEmpty() || "*/*".equals(mt)) mt = guessMime(name);
            shared.add(new SharedItem(name, mt, f));
            Log.d(TAG, "Shared file cached: " + name + " (" + mt + ")");
        } catch (Exception e) {
            Log.e(TAG, "addSharedUri", e);
        }
    }

    private String guessMime(String name) {
        String n = name.toLowerCase();
        if (n.endsWith(".png")) return "image/png";
        if (n.endsWith(".jpg") || n.endsWith(".jpeg")) return "image/jpeg";
        if (n.endsWith(".webp")) return "image/webp";
        if (n.endsWith(".avif")) return "image/avif";
        if (n.endsWith(".mp4") || n.endsWith(".m4v")) return "video/mp4";
        if (n.endsWith(".webm")) return "video/webm";
        if (n.endsWith(".mov")) return "video/quicktime";
        if (n.endsWith(".mkv")) return "video/x-matroska";
        return "application/octet-stream";
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleIntent(intent);
        if (webView != null) {
            webView.evaluateJavascript(
                    "window.swOnShared && window.swOnShared()", null);
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_CHOOSER_REQUEST && fileCallback != null) {
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null) {
                if (data.getClipData() != null) {
                    int n = data.getClipData().getItemCount();
                    results = new Uri[n];
                    for (int i = 0; i < n; i++) {
                        results[i] = data.getClipData().getItemAt(i).getUri();
                    }
                } else if (data.getData() != null) {
                    results = new Uri[]{data.getData()};
                }
            }
            fileCallback.onReceiveValue(results);
            fileCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }

    private static String esc(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\"", "\\\"")
                .replace("\n", "\\n").replace("\r", "\\r");
    }

    public class WebBridge {
        private OutputStream out;
        private Uri uri;
        private String fileName;

        @JavascriptInterface
        public void startFile(String name, String mime, long size, String folder) {
            fileName = name;
            try {
                String sub;
                String base;
                if ("pictures".equals(folder)) {
                    base = Environment.DIRECTORY_PICTURES;
                    sub = "SW StarRemover";
                } else if ("movies".equals(folder)) {
                    base = Environment.DIRECTORY_MOVIES;
                    sub = "SW StarRemover";
                } else {
                    base = Environment.DIRECTORY_DOWNLOADS;
                    sub = "SW StarRemover";
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
                    v.put(MediaStore.MediaColumns.MIME_TYPE, mime);
                    v.put(MediaStore.MediaColumns.RELATIVE_PATH, base + "/" + sub);
                    v.put(MediaStore.MediaColumns.IS_PENDING, 1);
                    Uri collection;
                    if (Environment.DIRECTORY_PICTURES.equals(base))
                        collection = MediaStore.Images.Media.EXTERNAL_CONTENT_URI;
                    else if (Environment.DIRECTORY_MOVIES.equals(base))
                        collection = MediaStore.Video.Media.EXTERNAL_CONTENT_URI;
                    else
                        collection = MediaStore.Downloads.EXTERNAL_CONTENT_URI;
                    uri = getContentResolver().insert(collection, v);
                    out = getContentResolver().openOutputStream(uri);
                } else {
                    File dir = new File(Environment.getExternalStoragePublicDirectory(base), sub);
                    if (!dir.exists()) dir.mkdirs();
                    File f = new File(dir, name);
                    uri = Uri.fromFile(f);
                    out = new FileOutputStream(f);
                }
            } catch (Exception e) {
                Log.e(TAG, "startFile", e);
                toast("Cannot create file: " + e.getMessage());
            }
        }

        @JavascriptInterface
        public void appendChunk(String b64) {
            try {
                if (out == null) return;
                out.write(Base64.decode(b64, Base64.DEFAULT));
            } catch (Exception e) {
                Log.e(TAG, "appendChunk", e);
            }
        }

        @JavascriptInterface
        public void finishFile() {
            try {
                if (out != null) { out.close(); out = null; }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && uri != null) {
                    ContentValues v = new ContentValues();
                    v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                    getContentResolver().update(uri, v, null, null);
                } else if (uri != null) {
                    sendBroadcast(new Intent(Intent.ACTION_MEDIA_SCANNER_SCAN_FILE, uri));
                }
                toast("Saved: " + fileName);
            } catch (Exception e) {
                Log.e(TAG, "finishFile", e);
            }
        }

        @JavascriptInterface
        public void setKeepScreenOn(boolean on) {
            runOnUiThread(() -> {
                if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        }

        @JavascriptInterface
        public String getSharedFiles() {
            StringBuilder sb = new StringBuilder("[");
            boolean first = true;
            for (int i = 0; i < shared.size(); i++) {
                SharedItem it = shared.get(i);
                if (!first) sb.append(",");
                first = false;
                sb.append("{\"name\":\"").append(esc(it.name))
                  .append("\",\"mime\":\"").append(esc(it.mime))
                  .append("\",\"url\":\"https://").append(ASSET_HOST)
                  .append("/__shared/").append(i).append("\"}");
            }
            sb.append("]");
            return sb.toString();
        }

        @JavascriptInterface
        public String getLaunchAction() {
            Intent intent = getIntent();
            if (intent != null) {
                String a = intent.getStringExtra("sw_action");
                if ("image".equals(a) || "video".equals(a)) return a;
                String type = intent.getType();
                if (type != null) {
                    if (type.startsWith("video/")) return "video";
                    if (type.startsWith("image/")) return "image";
                }
            }
            return "none";
        }

        @JavascriptInterface
        public void clearShared() {
            shared.clear();
        }

        @JavascriptInterface
        public void toast(String msg) {
            runOnUiThread(() -> Toast.makeText(MainActivity.this, msg, Toast.LENGTH_SHORT).show());
        }
    }
}
''')
print("✓ MainActivity.java v2 written")

# ============================================================
# sw-image-core.js
# ============================================================
core_js = r'''
(function(global){
  const SW = global.SWCore = {};
  ''' + wm_block + r'''

  function dec(s){
    const b = atob(s), u = new Float32Array(b.length);
    for (let i=0;i<b.length;i++) u[i]=b.charCodeAt(i)/255;
    return u;
  }
  function computeBBox(a,n,thr){
    let x0=n,y0=n,x1=-1,y1=-1;
    for(let y=0;y<n;y++) for(let x=0;x<n;x++){
      if(a[y*n+x]>thr){ if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y; }
    }
    if(x1<0) return {x0:0,y0:0,x1:n-1,y1:n-1,w:n,h:n};
    return {x0,y0,x1,y1,w:x1-x0+1,h:y1-y0+1};
  }
  function astroidMap(n,p,peak){
    p=p||0.68; peak=peak||0.5;
    const a=new Float32Array(n*n), cx=n/2, cy=n/2, R=n/2, SS=3;
    for(let y=0;y<n;y++) for(let x=0;x<n;x++){
      let acc=0;
      for(let sy=0;sy<SS;sy++) for(let sx=0;sx<SS;sx++){
        const ux=(x+(sx+.5)/SS-cx)/R, uy=(y+(sy+.5)/SS-cy)/R;
        const d=Math.pow(Math.abs(ux),p)+Math.pow(Math.abs(uy),p);
        if(d<=1) acc+=1;
        else acc+=Math.max(0, 0.16*Math.exp(-(ux*ux+uy*uy)*5.5));
      }
      a[y*n+x]=(acc/(SS*SS))*peak;
    }
    return a;
  }
  function makeBarBase(n,wRatio,hRatio,radiusRatio,peak){
    const a=new Float32Array(n*n);
    const w=wRatio*n, h=hRatio*n, r=Math.min(h/2, radiusRatio*h);
    const x0=(n-w)/2, y0=(n-h)/2, x1=x0+w, y1=y0+h;
    for(let y=0;y<n;y++) for(let x=0;x<n;x++){
      const dx=Math.max(x0+r-x,0,x-(x1-r));
      const dy=Math.max(y0+r-y,0,y-(y1-r));
      const d=Math.hypot(dx,dy);
      if(d<=r){
        let edge = d > r-1 ? (r-d) : 1;
        if(edge<0) edge=0; if(edge>1) edge=1;
        a[y*n+x]=peak*(0.75+0.25*edge);
      } else {
        a[y*n+x]=peak*Math.max(0, 0.10*Math.exp(-d*2.2));
      }
    }
    return a;
  }

  const WM_BASE = [];
  if (typeof SW_WM_B64 === 'object' && SW_WM_B64){
    if(SW_WM_B64.a48)   WM_BASE.push({id:'a48',   n:48,  a:dec(SW_WM_B64.a48),   group:'gemini'});
    if(SW_WM_B64.a96)   WM_BASE.push({id:'a96',   n:96,  a:dec(SW_WM_B64.a96),   group:'gemini'});
    if(SW_WM_B64.a96b)  WM_BASE.push({id:'a96b',  n:96,  a:dec(SW_WM_B64.a96b),  group:'gemini'});
    if(SW_WM_B64.a36v2) WM_BASE.push({id:'a36v2', n:36,  a:dec(SW_WM_B64.a36v2), group:'gemini'});
  }
  if (!WM_BASE.some(b=>b.group==='gemini')){
    WM_BASE.push({id:'ast48', n:48, a:astroidMap(48), group:'gemini'});
    WM_BASE.push({id:'ast96', n:96, a:astroidMap(96), group:'gemini'});
    WM_BASE.push({id:'ast36', n:36, a:astroidMap(36), group:'gemini'});
  }
  const presetDefs = {
    chatgpt:   {w:.88,h:.26,r:.5,peak:.72},
    midjourney:{w:.55,h:.34,r:.5,peak:.70},
    bing:      {w:.62,h:.32,r:.5,peak:.68},
    meta:      {w:.62,h:.30,r:.5,peak:.68},
    grok:      {w:.42,h:.36,r:.35,peak:.70},
    sora:      {w:.92,h:.22,r:.45,peak:.66},
    veo:       {w:.92,h:.22,r:.45,peak:.66},
    runway:    {w:.88,h:.24,r:.45,peak:.66}
  };
  for (const k in presetDefs){
    const d=presetDefs[k];
    WM_BASE.push({id:'preset_'+k, n:128, a:makeBarBase(128,d.w,d.h,d.r,d.peak), group:'preset', preset:k});
  }
  for (const b of WM_BASE) b.bbox = computeBBox(b.a, b.n, 0.02);

  SW.buildCustomBase = function(w,h,data){
    const n = Math.max(w,h);
    const a = new Float32Array(n*n);
    for(let y=0;y<n;y++) for(let x=0;x<n;x++){
      let v=0;
      if(x<w && y<h){
        const p=(y*w+x)*4;
        const alpha = data[p+3]/255;
        const lum = (0.299*data[p]+0.587*data[p+1]+0.114*data[p+2])/255;
        v = alpha > 0.05 ? alpha : lum;
      }
      a[y*n+x]=v;
    }
    const base={id:'custom_'+Date.now(), n, a, group:'custom'};
    base.bbox=computeBBox(a,n,0.02);
    return base;
  };

  const wmCache=new Map();
  function wmTemplate(base,size,fx,fy){
    const key=base.id+'|'+size+'|'+fx+'|'+fy;
    if(wmCache.has(key)) return wmCache.get(key);
    const n=base.n, f=n/size;
    const W=Math.ceil(size+Math.max(fx,fy))+1;
    const weights=off=>{
      const L=[];
      for(let x=0;x<W;x++){
        const u0=(x-off)*f, u1=(x+1-off)*f, row=[];
        for(let i=Math.max(0,Math.floor(u0));i<Math.min(n,Math.ceil(u1));i++){
          const ov=Math.min(u1,i+1)-Math.max(u0,i);
          if(ov>1e-6) row.push(i,ov/f);
        }
        L.push(row);
      }
      return L;
    };
    const WX=weights(fx), WY=weights(fy);
    const a=new Float32Array(W*W);
    for(let y=0;y<W;y++){
      const ry=WY[y];
      for(let x=0;x<W;x++){
        const rx=WX[x]; let acc=0;
        for(let j=0;j<ry.length;j+=2){
          const r=ry[j]*n; let s2=0;
          for(let i=0;i<rx.length;i+=2) s2+=base.a[r+rx[i]]*rx[i+1];
          acc+=s2*ry[j+1];
        }
        a[y*W+x]=acc;
      }
    }
    const P=[], A=(x,y)=>(x<0||y<0||x>=W||y>=W)?0:a[y*W+x];
    for(let y=-1;y<W;y++) for(let x=-1;x<W;x++){
      const a0=A(x,y), ah=A(x+1,y), av=A(x,y+1);
      if(y>=0 && Math.abs(ah-a0)>0.004) P.push(x,y,x+1,y,a0,ah);
      if(x>=0 && Math.abs(av-a0)>0.004) P.push(x,y,x,y+1,a0,av);
    }
    const t={a,W,P:Float32Array.from(P),size,fx,fy,base};
    if(wmCache.size>4000) wmCache.clear();
    wmCache.set(key,t); return t;
  }
  function wmScore(G,s,t,x0,y0,g){
    const P=t.P; let num=0,den=0;
    const un=(v,a)=>{ a=Math.min(a*g,0.99); return a>0.002?(v-a*255)/(1-a):v; };
    for(let k=0;k<P.length;k+=6){
      const i0=(y0+P[k+1])*s+x0+P[k];
      const i1=(y0+P[k+3])*s+x0+P[k+2];
      const w=Math.abs(P[k+5]-P[k+4]);
      const g0=G[i0], g1=G[i1];
      num+=w*Math.abs(un(g1,P[k+5])-un(g0,P[k+4]));
      den+=w*Math.abs(g1-g0);
    }
    return {r:num/(den+1e-6), den:den/(P.length/6+1e-6)};
  }
  function grayFrom(data){
    const N=data.length/4, G=new Float32Array(N);
    for(let i=0;i<N;i++){
      const p=i*4;
      G[i]=0.299*data[p]+0.587*data[p+1]+0.114*data[p+2];
    }
    return G;
  }
  function applyExactFull(data,w,h,t,ix,iy,g,doOutline){
    const W=t.W, a=t.a;
    for(let y=0;y<W;y++) for(let x=0;x<W;x++){
      const raw=a[y*W+x]*g;
      if(raw<0.012) continue;
      const al=Math.min(raw,0.99);
      const px=ix+x, py=iy+y;
      if(px<0||py<0||px>=w||py>=h) continue;
      const p=(py*w+px)*4;
      data[p]=(data[p]-al*255)/(1-al);
      data[p+1]=(data[p+1]-al*255)/(1-al);
      data[p+2]=(data[p+2]-al*255)/(1-al);
    }
    if(doOutline) outlineFixFull(data,w,h,t,ix,iy,g);
  }
  function outlineFixFull(data,w,h,t,ix,iy,g){
    const W=t.W, a=t.a;
    const A=(x,y)=>(x<0||y<0||x>=W||y>=W)?0:a[y*W+x]*g;
    const band=[];
    for(let y=-1;y<=W;y++) for(let x=-1;x<=W;x++){
      const gx=(A(x+1,y)-A(x-1,y))/2, gy=(A(x,y+1)-A(x,y-1))/2;
      if(Math.hypot(gx,gy)>0.018){
        const px=ix+x, py=iy+y;
        if(px>=2&&py>=2&&px<w-2&&py<h-2) band.push(px,py);
      }
    }
    if(!band.length) return;
    const R=2, sr2=2*20*20, ss2=2*(R/1.5)*(R/1.5);
    const out=new Float32Array(band.length/2*3);
    for(let b=0;b<band.length;b+=2){
      const cx=band[b], cy=band[b+1], c=(cy*w+cx)*4;
      let s0=0,s1=0,s2=0,ws=0;
      for(let dy=-R;dy<=R;dy++) for(let dx=-R;dx<=R;dx++){
        const q=((cy+dy)*w+cx+dx)*4;
        const d0=data[q]-data[c], d1=data[q+1]-data[c+1], d2=data[q+2]-data[c+2];
        const wt=Math.exp(-(dx*dx+dy*dy)/ss2-(d0*d0+d1*d1+d2*d2)/sr2);
        s0+=data[q]*wt; s1+=data[q+1]*wt; s2+=data[q+2]*wt; ws+=wt;
      }
      const idx=b/2*3;
      out[idx]=s0/ws; out[idx+1]=s1/ws; out[idx+2]=s2/ws;
    }
    for(let b=0;b<band.length;b+=2){
      const c=(band[b+1]*w+band[b])*4;
      data[c]=out[b/2*3]; data[c+1]=out[b/2*3+1]; data[c+2]=out[b/2*3+2];
    }
  }

  function candidateAt(G,s,base,m,gap,corner,dx,dy,g){
    const k=m/base.n;
    const bb=base.bbox;
    const gx0=bb.x0*k, gx1=bb.x1*k, gy0=bb.y0*k, gy1=bb.y1*k;
    let X,Y;
    if(corner==='BR'){ X=(s-gap)-gx1; Y=(s-gap)-gy1; }
    else if(corner==='BL'){ X=gap-gx0; Y=(s-gap)-gy1; }
    else if(corner==='TR'){ X=(s-gap)-gx1; Y=gap-gy0; }
    else { X=gap-gx0; Y=gap-gy0; }
    X+=dx; Y+=dy;
    const ix=Math.floor(X), iy=Math.floor(Y);
    const fx=+(X-ix).toFixed(3), fy=+(Y-iy).toFixed(3);
    if(ix<0||iy<0) return null;
    const t=wmTemplate(base,m,fx,fy);
    if(ix+t.W>s||iy+t.W>s) return null;
    const sc=wmScore(G,s,t,ix,iy,g);
    if(sc.den<0.8) return null;
    return {r:sc.r, base, t, ix, iy, g, m, X, Y, fx, fy, W:t.W, corner};
  }

  function sizesForBase(base){
    if(base.group==='preset') return [72,88,104,120,136,152,168,192,224,256];
    if(base.group==='custom') return [48,64,80,96,112,128,144,160,176,192,224,256];
    if(base.n===36) return [36,48,60];
    if(base.n===48) return [48,64,72,96,112];
    return [64,80,96,112,128,144,160,192,224,256];
  }
  const GAPS = [16,24,32,40,48,64,80,96,128,160];
  const GAINS = [0.5,0.75,1.0,1.35,1.75];

  function searchCorner(G,s,bases,corner,hintLocal,allowLoose){
    let pool=[];
    if(hintLocal){
      for(const base of bases){
        const mList=sizesForBase(base);
        for(const m of mList){
          if(m>s*0.5) continue;
          for(const g of GAINS){
            let X=hintLocal.x-m/2, Y=hintLocal.y-m/2;
            for(let dy=-3;dy<=3;dy+=1) for(let dx=-3;dx<=3;dx+=1){
              const ix=Math.round(X+dx), iy=Math.round(Y+dy);
              const fx=+(X+dx-ix).toFixed(3), fy=+(Y+dy-iy).toFixed(3);
              if(ix<0||iy<0) continue;
              const t=wmTemplate(base,m,fx,fy);
              if(ix+t.W>s||iy+t.W>s) continue;
              const sc=wmScore(G,s,t,ix,iy,g);
              if(sc.den<0.8) continue;
              pool.push({r:sc.r, base, t, ix, iy, g, m, X:X+dx, Y:Y+dy, fx, fy, W:t.W, corner});
            }
          }
        }
      }
    } else {
      for(const base of bases){
        const mList=sizesForBase(base);
        for(const m of mList){
          if(m>s*0.75) continue;
          for(const gap of GAPS){
            if(gap>s*0.45) continue;
            for(const g of GAINS){
              const c0=candidateAt(G,s,base,m,gap,corner,0,0,g);
              if(c0 && c0.r<0.92){
                pool.push(c0);
                for(let dy=-2;dy<=2;dy++) for(let dx=-2;dx<=2;dx++){
                  if(!dx&&!dy) continue;
                  const c=candidateAt(G,s,base,m,gap,corner,dx,dy,g);
                  if(c) pool.push(c);
                }
              }
            }
          }
        }
      }
    }
    if(!pool.length) return null;
    pool.sort((a,b)=>a.r-b.r);
    const top=pool.filter(c=>c.r < (allowLoose?0.85:0.72)).slice(0,4);
    if(!top.length) return null;
    let best=null;
    for(const c0 of top){
      let c=c0;
      const tryv=(base,m,X,Y,g)=>{
        const ix=Math.floor(X), iy=Math.floor(Y);
        const fx=+(X-ix).toFixed(3), fy=+(Y-iy).toFixed(3);
        if(ix<0||iy<0) return;
        const t=wmTemplate(base,m,fx,fy);
        if(ix+t.W>s||iy+t.W>s) return;
        const sc=wmScore(G,s,t,ix,iy,g);
        if(sc.den<0.8) return;
        if(sc.r<c.r) c={r:sc.r, base, t, ix, iy, g, m, X, Y, fx, fy, W:t.W, corner};
      };
      for(let pass=0;pass<2;pass++){
        const b1=c;
        for(let dm=-1.5;dm<=1.5;dm+=0.5){
          const k=(b1.m+dm)/b1.base.n;
          tryv(b1.base, b1.m+dm, b1.X, b1.Y, b1.g);
        }
        const b2=c;
        for(let dx=-0.75;dx<=0.75;dx+=0.25) tryv(b2.base,b2.m,b2.X+dx,b2.Y,b2.g);
        const b3=c;
        for(let dy=-0.75;dy<=0.75;dy+=0.25) tryv(b3.base,b3.m,b3.X,b3.Y+dy,b3.g);
        const b4=c;
        for(let dg=-0.08;dg<=0.0801;dg+=0.02) tryv(b4.base,b4.m,b4.X,b4.Y,+(b4.g+dg).toFixed(3));
      }
      if(!best || c.r<best.r) best=c;
    }
    if(!best) return null;
    if(best.r > (allowLoose?0.8:0.6)) return null;
    return best;
  }

  function inpaintDiffusion(data,w,h,mask){
    const N=w*h;
    const C=[new Float32Array(N),new Float32Array(N),new Float32Array(N)];
    for(let i=0;i<N;i++){ C[0][i]=data[i*4]; C[1][i]=data[i*4+1]; C[2][i]=data[i*4+2]; }
    const known=new Uint8Array(N);
    let left=0;
    for(let i=0;i<N;i++){ known[i]=mask[i]?0:1; if(mask[i]) left++; }
    let guard=0;
    while(left>0 && guard++<400){
      const front=[];
      for(let i=0;i<N;i++){
        if(known[i]) continue;
        const x=i%w, y=(i/w)|0;
        let a0=0,a1=0,a2=0,ws=0;
        for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++){
          if(!dx&&!dy) continue;
          const xx=x+dx, yy=y+dy;
          if(xx<0||yy<0||xx>=w||yy>=h) continue;
          const k=yy*w+xx;
          if(!known[k]) continue;
          const wt=(dx&&dy)?0.7:1;
          ws+=wt; a0+=C[0][k]*wt; a1+=C[1][k]*wt; a2+=C[2][k]*wt;
        }
        if(ws) front.push(i,a0/ws,a1/ws,a2/ws);
      }
      if(!front.length) break;
      for(let f=0;f<front.length;f+=4){
        const i=front[f];
        C[0][i]=front[f+1]; C[1][i]=front[f+2]; C[2][i]=front[f+3];
        known[i]=1; left--;
      }
    }
    const idx=[];
    for(let i=0;i<N;i++) if(mask[i]) idx.push(i);
    for(let it=0;it<20;it++){
      for(const i of idx){
        const x=i%w, y=(i/w)|0;
        let v0=0,v1=0,v2=0,k=0;
        if(x>0){ v0+=C[0][i-1]; v1+=C[1][i-1]; v2+=C[2][i-1]; k++; }
        if(x<w-1){ v0+=C[0][i+1]; v1+=C[1][i+1]; v2+=C[2][i+1]; k++; }
        if(y>0){ v0+=C[0][i-w]; v1+=C[1][i-w]; v2+=C[2][i-w]; k++; }
        if(y<h-1){ v0+=C[0][i+w]; v1+=C[1][i+w]; v2+=C[2][i+w]; k++; }
        C[0][i]=v0/k; C[1][i]=v1/k; C[2][i]=v2/k;
      }
    }
    for(const i of idx){ data[i*4]=C[0][i]; data[i*4+1]=C[1][i]; data[i*4+2]=C[2][i]; }
  }

  function inpaintExemplar(data,w,h,mask,level){
    const patchR = level>=3?4:(level===2?3:2);
    const searchStep = level>=3?2:3;
    const N=w*h;
    let left=0;
    for(let i=0;i<N;i++) if(mask[i]) left++;
    let iter=0;
    const maxIter = Math.min(4000, left*4+200);
    const conf=new Float32Array(N);
    for(let i=0;i<N;i++) conf[i]=mask[i]?0:1;

    function knownCount(px,py,r){
      let c=0,t=0;
      for(let dy=-r;dy<=r;dy++) for(let dx=-r;dx<=r;dx++){
        const x=px+dx,y=py+dy;
        if(x<0||y<0||x>=w||y>=h) continue;
        t++; if(!mask[y*w+x]) c++;
      }
      return t?c/t:0;
    }
    while(left>0 && iter++<maxIter){
      let best=-1, bestPri=-1;
      for(let y=patchR;y<h-patchR;y++){
        for(let x=patchR;x<w-patchR;x++){
          const i=y*w+x;
          if(!mask[i]) continue;
          let boundary=false;
          for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++){
            if(dx||dy){
              const xx=x+dx,yy=y+dy;
              if(xx>=0&&yy>=0&&xx<w&&yy<h && !mask[yy*w+xx]) boundary=true;
            }
          }
          if(!boundary) continue;
          const c=knownCount(x,y,patchR);
          if(c>bestPri){ bestPri=c; best=i; }
        }
      }
      if(best<0) break;
      const bx=best%w, by=(best/w)|0;
      let bestScore=1e18, bestX=-1, bestY=-1;
      for(let sy=patchR; sy<h-patchR; sy+=searchStep){
        for(let sx=patchR; sx<w-patchR; sx+=searchStep){
          let ok=true;
          for(let dy=-patchR;dy<=patchR && ok;dy++) for(let dx=-patchR;dx<=patchR;dx++){
            if(mask[(sy+dy)*w+(sx+dx)]){ ok=false; break; }
          }
          if(!ok) continue;
          let score=0;
          for(let dy=-patchR;dy<=patchR;dy++) for(let dx=-patchR;dx<=patchR;dx++){
            const i1=(by+dy)*w+(bx+dx), i2=(sy+dy)*w+(sx+dx);
            if(mask[i1]) continue;
            for(let c=0;c<3;c++){
              const d=data[i1*4+c]-data[i2*4+c];
              score+=d*d;
            }
          }
          if(score<bestScore){ bestScore=score; bestX=sx; bestY=sy; }
        }
      }
      if(bestX<0){
        // fallback fill single pixel diffusion
        let a0=0,a1=0,a2=0,ws=0;
        for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++){
          if(!dx&&!dy) continue;
          const xx=bx+dx, yy=by+dy;
          if(xx<0||yy<0||xx>=w||yy>=h) continue;
          const k=yy*w+xx;
          if(mask[k]) continue;
          const wt=(dx&&dy)?0.7:1;
          ws+=wt; a0+=data[k*4]*wt; a1+=data[k*4+1]*wt; a2+=data[k*4+2]*wt;
        }
        if(ws){ data[best*4]=a0/ws; data[best*4+1]=a1/ws; data[best*4+2]=a2/ws; }
        mask[best]=0; left--;
        continue;
      }
      for(let dy=-patchR;dy<=patchR;dy++) for(let dx=-patchR;dx<=patchR;dx++){
        const i1=(by+dy)*w+(bx+dx);
        if(!mask[i1]) continue;
        const i2=(bestY+dy)*w+(bestX+dx);
        for(let c=0;c<3;c++) data[i1*4+c]=data[i2*4+c];
        mask[i1]=0; left--;
      }
      if(best>=0 && mask[best]){ mask[best]=0; left--; }
    }
  }

  function basesForSettings(settings){
    if(settings && settings.customMask && settings.customMask.w && settings.customMask.data){
      const base = SW.buildCustomBase(settings.customMask.w, settings.customMask.h, settings.customMask.data);
      return [base];
    }
    const preset = (settings && settings.preset) || 'gemini';
    if(preset==='gemini') return WM_BASE.filter(b=>b.group==='gemini');
    if(preset==='custom') return WM_BASE.filter(b=>b.group==='gemini');
    const list = WM_BASE.filter(b=>b.group==='preset' && b.preset===preset);
    return list.length? list : WM_BASE.filter(b=>b.group==='gemini');
  }

  function wmBoxSize(w,h){
    const mn=Math.min(w,h);
    return Math.min(mn, Math.max(160, Math.round(mn*0.32)), 380);
  }
  SW.wmBoxSize = wmBoxSize;

  function processFullWithSettings(px,w,h,hint,lossy,settings){
    const s=wmBoxSize(w,h);
    const corners=[
      {id:'BR', bx:w-s, by:h-s},
      {id:'BL', bx:0,   by:h-s},
      {id:'TR', bx:w-s, by:0},
      {id:'TL', bx:0,   by:0}
    ];
    const bases=basesForSettings(settings);
    const allowLoose = settings && (settings.preset!=='gemini' || settings.customMask);
    const aiLevel = settings? (settings.aiInpaintLevel||0) : 0;

    let order=corners;
    if(hint){
      order=[...corners].sort((a,b)=>Math.hypot(hint.x-(a.bx+s/2),hint.y-(a.by+s/2))-Math.hypot(hint.x-(b.bx+s/2),hint.y-(b.by+s/2)));
    }
    let best=null, bestData=null, bestCorner=null;
    for(const c of order){
      const reg=ctxGetRegion(px,w,h,c.bx,c.by,s);
      const G=grayFrom(reg.data);
      let hl=null;
      if(hint && hint.x>=c.bx && hint.x<c.bx+s && hint.y>=c.by && hint.y<c.by+s){
        hl={x:hint.x-c.bx, y:hint.y-c.by};
      }
      const cand=searchCorner(G,s,bases,c.id,hl,allowLoose);
      if(cand){
        const score=cand.r;
        if(!best || score<best.r){
          best=cand; bestData=reg; bestCorner=c;
        }
        if(score<0.35 && !hint) break;
        if(hint && hl) break;
      }
      if(hint && hl) break;
    }

    if(best){
      // apply onto full px using full-image coordinates
      const gx = best.ix + bestCorner.bx;
      const gy = best.iy + bestCorner.by;
      const doOut = lossy || best.r>0.25 || (settings && settings.preset!=='gemini');
      applyExactFull(px,w,h,best.t,gx,gy,best.g,doOut);
      const cxm = gx + best.m/2, cym = gy + best.m/2;
      return {ok:true, x:Math.round(cxm), y:Math.round(cym), size:Math.round(best.m), box:[gx,gy,gx+best.t.W-1,gy+best.t.W-1], method:'exact', r:best.r};
    }

    // fallback: region lock / custom / preset with exemplar or diffusion
    if (hint || (settings && (settings.preset!=='gemini' || settings.customMask || (settings.regionLock && settings.regionLock!=='auto')))) {
      let corner=corners[0];
      if(settings && settings.regionLock && settings.regionLock!=='auto'){
        corner=corners.find(c=>c.id===settings.regionLock) || corner;
      }
      if(hint){
        corner=order[0];
      }
      const s2=s;
      const reg=ctxGetRegion(px,w,h,corner.bx,corner.by,s2);
      const mask=new Uint8Array(s2*s2);
      let cx=Math.round(s2*0.78), cy=Math.round(s2*0.86), rad=Math.max(18, s2*0.14);
      if(hint && hint.x>=corner.bx && hint.x<corner.bx+s2 && hint.y>=corner.by && hint.y<corner.by+s2){
        cx=hint.x-corner.bx; cy=hint.y-corner.by;
      }
      for(let y=0;y<s2;y++) for(let x=0;x<s2;x++){
        if(Math.hypot(x-cx,y-cy)<=rad) mask[y*s2+x]=1;
      }
      if(aiLevel>=2) inpaintExemplar(reg.data,s2,s2,mask,aiLevel);
      else inpaintDiffusion(reg.data,s2,s2,mask);
      ctxPutRegion(px,w,h,corner.bx,corner.by,s2,reg.data);
      return {ok:true, x:corner.bx+cx, y:corner.by+cy, size:Math.round(rad*2), box:[corner.bx,corner.by,corner.bx+s2-1,corner.by+s2-1], method:'fill'};
    }
    return {ok:false};
  }

  function ctxGetRegion(px,w,h,bx,by,s){
    const data=new Uint8ClampedArray(s*s*4);
    for(let y=0;y<s;y++){
      const src=((by+y)*w+bx)*4;
      data.set(px.subarray(src,src+s*4), y*s*4);
    }
    return {data};
  }
  function ctxPutRegion(px,w,h,bx,by,s,data){
    for(let y=0;y<s;y++){
      const dst=((by+y)*w+bx)*4;
      px.set(data.subarray(y*s*4,(y+1)*s*4), dst);
    }
  }

  SW.removeStarPixels = function(px,w,h,hint,lossy,settings){
    return processFullWithSettings(px,w,h,hint,lossy,settings||{});
  };

  SW.upscaleImageData = function(data,w,h,factor){
    if(factor<=1) return {data,w,h};
    const steps = factor>=4?2:(factor>=2?1:0);
    let curW=w, curH=h, cur=data;
    for(let st=0; st<(factor>=4?2:1); st++){
      const scale = factor>=4?2:factor;
      const nw=Math.round(curW*scale), nh=Math.round(curH*scale);
      const out=new Uint8ClampedArray(nw*nh*4);
      for(let y=0;y<nh;y++){
        const sy=(y+0.5)/scale-0.5;
        const y0=Math.max(0,Math.floor(sy)), y1=Math.min(curH-1,y0+1);
        const fy=Math.max(0,Math.min(1,sy-y0));
        for(let x=0;x<nw;x++){
          const sx=(x+0.5)/scale-0.5;
          const x0=Math.max(0,Math.floor(sx)), x1=Math.min(curW-1,x0+1);
          const fx=Math.max(0,Math.min(1,sx-x0));
          const i00=(y0*curW+x0)*4, i10=(y0*curW+x1)*4, i01=(y1*curW+x0)*4, i11=(y1*curW+x1)*4;
          const o=(y*nw+x)*4;
          for(let c=0;c<4;c++){
            const v00=cur[i00+c], v10=cur[i10+c], v01=cur[i01+c], v11=cur[i11+c];
            const top=v00*(1-fx)+v10*fx, bot=v01*(1-fx)+v11*fx;
            out[o+c]=top*(1-fy)+bot*fy;
          }
        }
      }
      // unsharp mask
      if(nw*nh < 12000000){
        const sharp=new Uint8ClampedArray(out.length);
        for(let y=1;y<nh-1;y++){
          for(let x=1;x<nw-1;x++){
            const o=(y*nw+x)*4;
            for(let c=0;c<3;c++){
              const blur=(out[((y-1)*nw+x)*4+c]+out[((y+1)*nw+x)*4+c]+out[(y*nw+x-1)*4+c]+out[(y*nw+x+1)*4+c])/4;
              sharp[o+c]=Math.max(0,Math.min(255, out[o+c]*1.35 - blur*0.35));
            }
            sharp[o+3]=out[o+3];
          }
        }
        // borders copy
        for(let x=0;x<nw;x++){ sharp[x*4]=out[x*4]; sharp[x*4+1]=out[x*4+1]; sharp[x*4+2]=out[x*4+2]; sharp[x*4+3]=out[x*4+3]; const b=((nh-1)*nw+x)*4; sharp[b]=out[b]; sharp[b+1]=out[b+1]; sharp[b+2]=out[b+2]; sharp[b+3]=out[b+3]; }
        for(let y=0;y<nh;y++){ let o=(y*nw)*4; sharp[o]=out[o]; sharp[o+1]=out[o+1]; sharp[o+2]=out[o+2]; sharp[o+3]=out[o+3]; o=(y*nw+nw-1)*4; sharp[o]=out[o]; sharp[o+1]=out[o+1]; sharp[o+2]=out[o+2]; sharp[o+3]=out[o+3]; }
        cur=sharp;
      } else cur=out;
      curW=nw; curH=nh;
    }
    return {data:cur, w:curW, h:curH};
  };

  SW.makeVideoProcessor = function(w,h,settings){
    const s=wmBoxSize(w,h);
    const corners=[
      {id:'BR', bx:w-s, by:h-s},
      {id:'BL', bx:0,   by:h-s},
      {id:'TR', bx:w-s, by:0},
      {id:'TL', bx:0,   by:0}
    ];
    const bases=basesForSettings(settings);
    const allowLoose = settings && (settings.preset!=='gemini' || settings.customMask);
    let locked=null, attempts=0;
    const forced = settings && settings.regionLock && settings.regionLock!=='auto' ? settings.regionLock : null;
    return {
      process(canvas){
        const ctx=canvas.getContext('2d',{willReadFrequently:true});
        if(!locked && attempts<5){
          attempts++;
          const order = forced ? corners.filter(c=>c.id===forced).concat(corners.filter(c=>c.id!==forced)) : corners;
          let best=null;
          for(const c of order){
            const img=ctx.getImageData(c.bx,c.by,s,s);
            const G=grayFrom(img.data);
            const cand=searchCorner(G,s,bases,c.id,null,allowLoose);
            if(cand){
              if(!best || cand.r<best.r){ best=cand; best.corner=c; }
              if(cand.r<0.35) break;
            }
          }
          if(best){
            locked={type:'exact', corner:best.corner, cand:best, s, doOutline:true};
          } else if (forced || (settings && (settings.preset!=='gemini' || settings.customMask))){
            const c = forced ? corners.find(x=>x.id===forced) : corners[0];
            locked={type:'fill', corner:c, s, blob:{cx:s*0.78, cy:s*0.86, m:Math.max(24,s*0.16)}};
          }
        }
        if(!locked) return;
        if(locked.type==='exact'){
          const c=locked.corner, cand=locked.cand;
          const img=ctx.getImageData(c.bx,c.by,s,s);
          const data=img.data;
          const W=cand.t.W, a=cand.t.a, g=cand.g;
          for(let y=0;y<W;y++) for(let x=0;x<W;x++){
            const raw=a[y*W+x]*g; if(raw<0.012) continue;
            const al=Math.min(raw,0.99);
            const px=cand.ix+x, py=cand.iy+y;
            if(px<0||py<0||px>=s||py>=s) continue;
            const p=(py*s+px)*4;
            data[p]=(data[p]-al*255)/(1-al);
            data[p+1]=(data[p+1]-al*255)/(1-al);
            data[p+2]=(data[p+2]-al*255)/(1-al);
          }
          // outline fix on region
          if(locked.doOutline){
            // reuse applyExactFull logic on region data? quick inline call:
            // use same outline fix on region
            const A=(x,y)=>(x<0||y<0||x>=W||y>=W)?0:a[y*W+x]*g;
            const band=[];
            for(let y=-1;y<=W;y++) for(let x=-1;x<=W;x++){
              const gx=(A(x+1,y)-A(x-1,y))/2, gy=(A(x,y+1)-A(x,y-1))/2;
              if(Math.hypot(gx,gy)>0.018){
                const px=cand.ix+x, py=cand.iy+y;
                if(px>=2&&py>=2&&px<s-2&&py<s-2) band.push(px,py);
              }
            }
            if(band.length){
              const R=2, sr2=2*20*20, ss2=2*2.25;
              const outv=new Float32Array(band.length/2*3);
              for(let b=0;b<band.length;b+=2){
                const cx=band[b], cy=band[b+1], cc=(cy*s+cx)*4;
                let s0=0,s1=0,s2=0,ws=0;
                for(let dy=-R;dy<=R;dy++) for(let dx=-R;dx<=R;dx++){
                  const q=((cy+dy)*s+cx+dx)*4;
                  const d0=data[q]-data[cc], d1=data[q+1]-data[cc+1], d2=data[q+2]-data[cc+2];
                  const wt=Math.exp(-(dx*dx+dy*dy)/ss2-(d0*d0+d1*d1+d2*d2)/sr2);
                  s0+=data[q]*wt; s1+=data[q+1]*wt; s2+=data[q+2]*wt; ws+=wt;
                }
                const idx=b/2*3;
                outv[idx]=s0/ws; outv[idx+1]=s1/ws; outv[idx+2]=s2/ws;
              }
              for(let b=0;b<band.length;b+=2){
                const cc=(band[b+1]*s+band[b])*4;
                data[cc]=outv[b/2*3]; data[cc+1]=outv[b/2*3+1]; data[cc+2]=outv[b/2*3+2];
              }
            }
          }
          ctx.putImageData(img, c.bx, c.by);
        } else {
          // fill
          const c=locked.corner;
          const img=ctx.getImageData(c.bx,c.by,s,s);
          const data=img.data;
          const mask=new Uint8Array(s*s);
          const {cx,cy,m}=locked.blob;
          for(let y=0;y<s;y++) for(let x=0;x<s;x++) if(Math.hypot(x-cx,y-cy)<=m/2) mask[y*s+x]=1;
          const lvl = settings? (settings.aiInpaintLevel||0):0;
          if(lvl>=2) inpaintExemplar(data,s,s,mask,lvl);
          else inpaintDiffusion(data,s,s,mask);
          ctx.putImageData(img, c.bx, c.by);
        }
      }
    };
  };
})(window);
'''

open(os.path.join(ASSETS, "sw-image-core.js"), "w", encoding="utf-8").write(core_js)
print("✓ sw-image-core.js written:", len(core_js), "bytes")

# ============================================================
# sw-worker.js
# ============================================================
worker_js = r'''
importScripts('sw-image-core.js');
self.onmessage = function(e){
  const d = e.data || {};
  try {
    if (d.cmd === 'upscale') {
      const res = SWCore.upscaleImageData(d.data, d.w, d.h, d.factor);
      self.postMessage({ id: d.id, ok: true, data: res.data, w: res.w, h: res.h }, [res.data.buffer]);
    } else if (d.cmd === 'ping') {
      self.postMessage({ id: d.id, ok: true, pong: true });
    }
  } catch (err) {
    self.postMessage({ id: d.id, ok: false, error: String(err) });
  }
};
'''
open(os.path.join(ASSETS, "sw-worker.js"), "w", encoding="utf-8").write(worker_js)

# ============================================================
# IMAGE ENGINE PATCH
# ============================================================
SW_IMG_CSS = r'''
<style id="sw-ultimate-theme">
:root{
  --bg:#0a0b10; --surface:rgba(255,255,255,.045); --ink:#eef1f7; --muted:#8b95ab;
  --line:rgba(255,255,255,.13); --accent:#7c5cff; --accent-ink:#fff;
  --accent2:#37b8ff; --ok:#4ade80; --warn:#ffb020; color-scheme:dark;
}
@media (prefers-color-scheme:light){
  :root:not([data-theme="dark"]){
    --bg:#f5f7fc; --surface:rgba(255,255,255,.82); --ink:#0d1220; --muted:#5f6a80;
    --line:rgba(12,20,40,.15); --accent:#5b3df5; --accent-ink:#fff;
    --accent2:#0ea5e9; --ok:#16a34a; --warn:#c2740a; color-scheme:light;
  }
}
:root[data-theme="light"]{
  --bg:#f5f7fc; --surface:rgba(255,255,255,.82); --ink:#0d1220; --muted:#5f6a80;
  --line:rgba(12,20,40,.15); --accent:#5b3df5; --accent-ink:#fff;
  --accent2:#0ea5e9; --ok:#16a34a; --warn:#c2740a; color-scheme:light;
}
html, body { background: transparent !important; color: var(--ink) !important; margin:0 !important; padding:0 !important; overflow-x:hidden !important; }
main { max-width:100% !important; margin:0 !important; padding:0 0 18px 0 !important; }
main > h1, main > .lede, main > .note { display:none !important; }
.inapp { background:linear-gradient(135deg,var(--accent),var(--accent2)) !important; color:#fff !important; border-radius:14px !important; padding:13px 16px !important; font-size:.88rem !important; border:0 !important; margin:0 0 16px 0 !important; }
.drop { align-items:center !important; text-align:center !important; justify-content:center !important; gap:12px !important; padding:36px 18px !important; border:2px dashed var(--line) !important; border-radius:22px !important; background:var(--surface) !important; transition:all .25s cubic-bezier(.4,0,.2,1) !important; position:relative !important; overflow:hidden !important; }
.drop:hover, .drop.over { border-color:var(--accent) !important; background:rgba(255,255,255,.075) !important; }
.sw-drop-icon { width:64px; height:64px; border-radius:19px; display:grid; place-items:center; background:linear-gradient(140deg,rgba(124,92,255,.25),rgba(55,184,255,.18)); border:1px solid var(--line); margin:0 auto 2px auto; }
.sw-drop-icon svg { width:27px; height:27px; fill:none; stroke:var(--accent); stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
.drop strong { font-size:1.3rem !important; font-weight:750 !important; color:var(--ink) !important; }
.drop span { color:var(--muted) !important; font-size:.9rem !important; }
ul { gap:18px !important; }
li { background:var(--surface) !important; border:1px solid var(--line) !important; border-radius:22px !important; padding:16px !important; box-shadow:0 12px 34px rgba(0,0,0,.3) !important; color:var(--ink) !important; }
.loupe { background:#000 !important; box-shadow:0 0 0 3px var(--surface),0 0 0 5px var(--line) !important; }
.stage { background:#000 !important; border-radius:16px !important; box-shadow:inset 0 0 0 1px var(--line) !important; }
.name { color:var(--ink) !important; font-weight:700 !important; }
.status { color:var(--muted) !important; }
.status.ok { color:var(--ok) !important; }
.status.warn { color:var(--warn) !important; }
.tag { background:rgba(0,0,0,.68) !important; color:#fff !important; backdrop-filter:blur(6px); font-weight:700 !important; padding:5px 13px !important; font-size:.8rem !important; }
button, .primary, .ghost { border-radius:12px !important; font-weight:700 !important; min-height:44px !important; padding:10px 18px !important; font-size:.92rem !important; }
.primary { background:linear-gradient(135deg,var(--accent),var(--accent2)) !important; color:#fff !important; border:0 !important; box-shadow:0 8px 24px -10px var(--accent) !important; }
.ghost { background:rgba(255,255,255,.07) !important; color:var(--ink) !important; border:1px solid var(--line) !important; }
</style>
'''

IMG_BRIDGE = r'''
<script src="sw-image-core.js"></script>
<script id="sw-image-bridge">
(function(){
  const ENGINE='image';
  let settings={ preset:'gemini', imageFormat:'png', imageQuality:0.95, exifScrub:true, keepScreenOn:true, autoHistory:true, aiInpaintLevel:0, aiUpscale:1, saveFolder:'pictures', lang:'en', customMask:null, regionLock:'auto' };
  let keepTimer=null;

  function post(msg){ try{ window.parent.postMessage(msg,'*'); }catch(e){} }
  function keepAwake(on){
    post({type:'sw-keep-awake', engine:ENGINE, on:on});
    clearTimeout(keepTimer);
    if(on) keepTimer=setTimeout(()=>post({type:'sw-keep-awake', engine:ENGINE, on:false}), 120000);
  }
  function toast(text){ post({type:'sw-toast', text:text}); }

  async function saveBlobChunked(blob, filename, folder){
    if (window.Android && window.Android.startFile){
      const CHUNK=256*1024;
      const buf=await blob.arrayBuffer();
      const bytes=new Uint8Array(buf);
      window.Android.startFile(filename, blob.type||'application/octet-stream', bytes.length, folder||'pictures');
      for(let i=0;i<bytes.length;i+=CHUNK){
        const slice=bytes.subarray(i,Math.min(i+CHUNK,bytes.length));
        let bin='';
        for(let j=0;j<slice.length;j++) bin+=String.fromCharCode(slice[j]);
        window.Android.appendChunk(btoa(bin));
        if(i%(1024*1024)<CHUNK) await new Promise(r=>setTimeout(r,0));
      }
      window.Android.finishFile();
      return true;
    }
    const a=document.createElement('a');
    const url=URL.createObjectURL(blob);
    a.href=url; a.download=filename;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(()=>URL.revokeObjectURL(url),5000);
    return true;
  }

  // capture blob urls
  const _blobs=new Map();
  const _origCreate=URL.createObjectURL.bind(URL);
  URL.createObjectURL=function(obj){
    const url=_origCreate(obj);
    try{ if(obj instanceof Blob) _blobs.set(url,obj); }catch(e){}
    return url;
  };
  async function resolveBlob(a){
    if(_blobs.has(a.href)) return _blobs.get(a.href);
    if(a.href && a.href.indexOf('blob:')===0){
      try{ const r=await fetch(a.href); return await r.blob(); }catch(e){}
    }
    return null;
  }

  let worker=null;
  try{ worker=new Worker('sw-worker.js'); }catch(e){ worker=null; }
  function workerUpscale(data,w,h,factor){
    if(!worker) return Promise.resolve(null);
    return new Promise(resolve=>{
      const id=Date.now()+Math.random();
      const handler=ev=>{
        if(ev.data && ev.data.id===id){
          worker.removeEventListener('message',handler);
          if(ev.data.ok) resolve({data:ev.data.data,w:ev.data.w,h:ev.data.h});
          else resolve(null);
        }
      };
      worker.addEventListener('message',handler);
      worker.postMessage({cmd:'upscale', id, data:data, w, h, factor}, [data.buffer]);
      setTimeout(()=>{ worker.removeEventListener('message',handler); resolve(null); }, 20000);
    });
  }

  async function exportCanvas(canvas, fmt, quality){
    const tryTypes = [];
    if(fmt==='jpeg'||fmt==='jpg') tryTypes.push('image/jpeg');
    else if(fmt==='webp') tryTypes.push('image/webp');
    else if(fmt==='avif') tryTypes.push('image/avif');
    else tryTypes.push('image/png');
    tryTypes.push('image/png');
    for(const t of tryTypes){
      const blob=await new Promise(r=>canvas.toBlob(r,t,quality));
      if(blob && blob.size>0) return {blob, type:t};
    }
    return null;
  }

  async function finalizeImage(blob, filename, a){
    try{
      const bmp=await createImageBitmap(blob);
      let w=bmp.width, h=bmp.height;
      let canvas=document.createElement('canvas');
      canvas.width=w; canvas.height=h;
      let ctx=canvas.getContext('2d');
      ctx.drawImage(bmp,0,0);
      bmp.close && bmp.close();

      const factor = settings.aiUpscale||1;
      if(factor>1){
        const imgData=ctx.getImageData(0,0,w,h);
        let up=null;
        if(worker && w*h>500000){
          up=await workerUpscale(imgData.data, w, h, factor);
        }
        if(!up){
          const res=SWCore.upscaleImageData(imgData.data,w,h,factor);
          up={data:res.data,w:res.w,h:res.h};
        }
        const nc=document.createElement('canvas');
        nc.width=up.w; nc.height=up.h;
        nc.getContext('2d').putImageData(new ImageData(up.data, up.w, up.h),0,0);
        canvas=nc; w=up.w; h=up.h; ctx=nc.getContext('2d');
      }

      const fmt = settings.imageFormat||'png';
      const q = settings.imageQuality||0.95;
      const exp = await exportCanvas(canvas, fmt, q);
      if(!exp){ toast('Export failed'); return; }

      const ext = exp.type.includes('jpeg')?'jpg':exp.type.includes('webp')?'webp':exp.type.includes('avif')?'avif':'png';
      const outName = filename.replace(/\.[^.]+$/,'') + '-SW-Clean.' + ext;

      // thumbnail
      let thumb='';
      try{
        const tc=document.createElement('canvas');
        const tw=160, th=Math.max(1, Math.round(h*160/w));
        tc.width=tw; tc.height=th;
        tc.getContext('2d').drawImage(canvas,0,0,tw,th);
        thumb=tc.toDataURL('image/jpeg',0.7);
      }catch(e){}

      if(settings.autoHistory){
        post({type:'sw-history-add', engine:ENGINE, kind:'image', name:outName, blob:exp.blob, thumb:thumb, size:exp.blob.size});
      }
      const folder = settings.saveFolder==='downloads'?'downloads':(settings.saveFolder==='pictures'?'pictures':'pictures');
      await saveBlobChunked(exp.blob, outName, folder);
      toast('Saved: '+outName);
    }catch(err){
      console.error(err);
      toast('Save failed: '+(err&&err.message?err.message:err));
    }
  }

  function interceptAnchor(a){
    return new Promise(async resolve=>{
      const blob=await resolveBlob(a);
      const name=a.download||'download';
      if(!blob){ resolve(false); return; }
      if(name.toLowerCase().endsWith('.zip')){
        await saveBlobChunked(blob, name, 'downloads');
        resolve(true);
        return;
      }
      await finalizeImage(blob, name, a);
      resolve(true);
    });
  }

  document.addEventListener('click', e=>{
    const a=e.target && e.target.closest ? e.target.closest('a[download]') : null;
    if(!a) return;
    e.preventDefault(); e.stopImmediatePropagation();
    interceptAnchor(a);
  }, true);

  const origClick=HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click=function(){
    if(this.download && this.href){
      interceptAnchor(this);
      return;
    }
    return origClick.apply(this,arguments);
  };

  // override removeSmallStar for presets/custom/AI
  const origRemove = window.removeSmallStar;
  window.removeSmallStar = function(px,w,h,hint,lossy){
    const needCore = settings.preset!=='gemini' || settings.customMask || settings.aiInpaintLevel>0;
    if(!needCore && typeof origRemove==='function'){
      return origRemove(px,w,h,hint,lossy);
    }
    let res = SWCore.removeStarPixels(px,w,h,hint,lossy,settings);
    if((!res || !res.ok) && typeof origRemove==='function'){
      res = origRemove(px,w,h,hint,lossy);
    }
    return res || {ok:false};
  };

  function applyLang(lang){
    if(lang!=='ta') return;
    const map = {
      'Add your photo here':'உங்கள் படத்தை இங்கே சேர்க்கவும்',
      'tap to choose, or drop it here · one or many':'தட்டி தேர்வு செய்யவும் · ஒன்று அல்லது பல',
      'Save all as zip':'அனைத்தையும் ZIP ஆக சேமி',
      'Photos are saved as PNG, the same size as the original. The hidden SynthID mark inside the photo is not touched.':'படங்கள் PNG ஆக சேமிக்கப்படும். SynthID மாற்றப்படாது.',
      'Use it on pictures you made yourself. If AI made it, say so when you post.':'நீங்கள் உருவாக்கிய படங்களுக்கு மட்டும் பயன்படுத்தவும்.'
    };
    const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    let node;
    while((node=walker.nextNode())){
      const t=node.nodeValue.trim();
      if(map[t]) node.nodeValue=node.nodeValue.replace(t, map[t]);
    }
  }

  window.addEventListener('message', ev=>{
    const d=ev.data||{};
    if(d.type==='sw-theme'){ document.documentElement.dataset.theme=d.theme; }
    if(d.type==='sw-settings'){ settings=Object.assign(settings, d.settings||{}); }
    if(d.type==='sw-lang'){ settings.lang=d.lang; applyLang(d.lang); }
    if(d.type==='sw-open-files'){
      (async()=>{
        const files=[];
        for(const it of (d.files||[])){
          try{
            const r=await fetch(it.url);
            const b=await r.blob();
            files.push(new File([b], it.name||('shared_'+files.length), {type:it.type||b.type}));
          }catch(e){}
        }
        if(!files.length) return;
        const input=document.getElementById('file')||document.querySelector('input[type=file]');
        if(!input){ toast('Input not found'); return; }
        const dt=new DataTransfer();
        for(const f of files) dt.items.add(f);
        input.files=dt.files;
        input.dispatchEvent(new Event('change',{bubbles:true}));
        keepAwake(true);
      })();
    }
    if(d.type==='sw-measure'){ postHeight(); }
  });

  function postHeight(){
    const h=Math.max(document.body?document.body.scrollHeight:0, document.documentElement?document.documentElement.scrollHeight:0);
    if(h>0) post({type:'sw-height', engine:ENGINE, height:h+28});
  }
  let rt=null;
  function scheduleHeight(){ clearTimeout(rt); rt=setTimeout(postHeight,80); }
  window.addEventListener('DOMContentLoaded',()=>{
    postHeight(); setTimeout(postHeight,300);
    try{
      if(window.ResizeObserver){
        new ResizeObserver(scheduleHeight).observe(document.documentElement);
        if(document.body) new ResizeObserver(scheduleHeight).observe(document.body);
      }
      if(window.MutationObserver && document.body){
        new MutationObserver(scheduleHeight).observe(document.body,{childList:true,subtree:true,attributes:true});
      }
    }catch(e){}
    const input=document.getElementById('file');
    if(input){
      input.addEventListener('change',()=>{ if(input.files && input.files.length) keepAwake(true); }, true);
    }
  });
  setInterval(postHeight, 1200);
  window.swOnShared = ()=>{};
})();
</script>
'''

img_out = img_html
img_out = img_out.replace("<title>Gemini Star Remover</title>", "<title>SW StarRemover - Images</title>")
img_out = img_out.replace("<strong>Add your photo here</strong>",
  '<span class="sw-drop-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5"/><path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11A2.5 2.5 0 0 0 20 18.5V15"/></svg></span><strong>Drop your images here</strong>')
img_out = img_out.replace("<span>tap to choose, or drop it here · one or many</span>",
  '<span class="sub">or click to choose · PNG, JPG, WEBP, AVIF · one or many</span>')
if "</head>" in img_out:
    img_out = img_out.replace("</head>", SW_IMG_CSS + "</head>", 1)
if "</body>" in img_out:
    img_out = img_out.replace("</body>", IMG_BRIDGE + "</body>", 1)
else:
    img_out += IMG_BRIDGE
open(os.path.join(ASSETS, "image.html"), "w", encoding="utf-8").write(img_out)
print("✓ image.html patched:", len(img_out), "bytes")

# ============================================================
# VIDEO LEGACY PATCH (minimal bridge + theme CSS)
# ============================================================
LEGACY_CSS = r'''
<style id="sw-legacy-theme">
:root{
  --bg:transparent; --surface:rgba(255,255,255,.045); --ink:#eef1f7; --muted:#8b95ab;
  --line:rgba(255,255,255,.13); --accent:#7c5cff; --accent-ink:#fff;
  --ok:#4ade80; --warn:#ffb020; color-scheme:dark;
}
:root[data-theme="light"]{
  --bg:transparent; --surface:rgba(255,255,255,.82); --ink:#0d1220; --muted:#5f6a80;
  --line:rgba(12,20,40,.15); --accent:#5b3df5; --accent-ink:#fff;
  --ok:#16a34a; --warn:#c2740a; color-scheme:light;
}
html, body { background:transparent !important; color:var(--ink) !important; margin:0 !important; padding:0 !important; overflow-x:hidden !important; }
main { max-width:100% !important; margin:0 !important; padding:0 0 14px 0 !important; }
main > h1, main > .lede, main > .note { display:none !important; }
.inapp { display:none !important; }
.drop { align-items:center !important; text-align:center !important; justify-content:center !important; gap:12px !important; padding:36px 18px !important; border:2px dashed var(--line) !important; border-radius:22px !important; background:var(--surface) !important; }
.drop strong { font-size:1.3rem !important; font-weight:750 !important; color:var(--ink) !important; }
.drop span { color:var(--muted) !important; font-size:.9rem !important; }
li { background:var(--surface) !important; border:1px solid var(--line) !important; border-radius:22px !important; padding:16px !important; box-shadow:0 12px 34px rgba(0,0,0,.3) !important; color:var(--ink) !important; }
.stage { background:#000 !important; border-radius:16px !important; box-shadow:inset 0 0 0 1px var(--line) !important; }
.name { color:var(--ink) !important; font-weight:700 !important; }
.status { color:var(--muted) !important; }
.status.ok { color:var(--ok) !important; }
.status.warn { color:var(--warn) !important; }
.track { background:rgba(255,255,255,.16) !important; height:6px !important; border-radius:999px !important; }
.track i { background:linear-gradient(90deg,var(--accent),#37b8ff) !important; border-radius:999px !important; }
button, .primary, .ghost { border-radius:12px !important; font-weight:700 !important; min-height:44px !important; padding:10px 18px !important; font-size:.92rem !important; }
.primary { background:linear-gradient(135deg,var(--accent),#37b8ff) !important; color:#fff !important; border:0 !important; box-shadow:0 8px 24px -10px var(--accent) !important; }
.ghost { background:rgba(255,255,255,.07) !important; color:var(--ink) !important; border:1px solid var(--line) !important; }
.tag { background:rgba(0,0,0,.68) !important; color:#fff !important; backdrop-filter:blur(6px); font-weight:700 !important; padding:5px 13px !important; font-size:.8rem !important; }
.stage .tag.good { background:linear-gradient(135deg,var(--accent),#37b8ff) !important; color:#fff !important; }
</style>
'''
LEGACY_BRIDGE = r'''
<script id="sw-legacy-bridge">
(function(){
  const ENGINE='video-legacy';
  function post(msg){ try{ window.parent.postMessage(msg,'*'); }catch(e){} }
  function postHeight(){
    const h=Math.max(document.body?document.body.scrollHeight:0, document.documentElement?document.documentElement.scrollHeight:0);
    if(h>0) post({type:'sw-height', engine:ENGINE, height:h+20});
  }
  window.addEventListener('message', ev=>{
    const d=ev.data||{};
    if(d.type==='sw-theme'){ document.documentElement.dataset.theme=d.theme; }
    if(d.type==='sw-lang'){ applyLang(d.lang); }
    if(d.type==='sw-measure'){ postHeight(); }
  });
  function applyLang(lang){
    if(lang!=='ta') return;
    const map={
      'Add your video here':'உங்கள் வீடியோவை இங்கே சேர்க்கவும்',
      'tap to choose, or drop it here · one or many':'தட்டி தேர்வு செய்யவும் · ஒன்று அல்லது பல'
    };
    const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    let node;
    while((node=walker.nextNode())){
      const t=node.nodeValue.trim();
      if(map[t]) node.nodeValue=node.nodeValue.replace(t, map[t]);
    }
  }
  let rt=null;
  function schedule(){ clearTimeout(rt); rt=setTimeout(postHeight,80); }
  window.addEventListener('DOMContentLoaded',()=>{
    postHeight(); setTimeout(postHeight,400);
    try{
      if(window.ResizeObserver){
        new ResizeObserver(schedule).observe(document.documentElement);
        if(document.body) new ResizeObserver(schedule).observe(document.body);
      }
      if(window.MutationObserver && document.body){
        new MutationObserver(schedule).observe(document.body,{childList:true,subtree:true,attributes:true});
      }
    }catch(e){}
  });
  setInterval(postHeight, 1200);
})();
</script>
'''
leg_out = vid_html
leg_out = leg_out.replace("<title>Gemini Star Remover for Videos</title>", "<title>SW StarRemover - Videos Legacy</title>")
leg_out = leg_out.replace("<strong>Add your video here</strong>",
  '<span class="sw-drop-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="13" height="13" rx="2.5"/><path d="m16 10.5 5.5-3v9l-5.5-3z"/></svg></span><strong>Drop your videos here</strong>')
leg_out = leg_out.replace("<span>tap to choose, or drop it here · one or many</span>",
  '<span class="sub">or click to choose · MP4, WEBM, MOV · auto star detection</span>')
if "</head>" in leg_out:
    leg_out = leg_out.replace("</head>", LEGACY_CSS + "</head>", 1)
if "</body>" in leg_out:
    leg_out = leg_out.replace("</body>", LEGACY_BRIDGE + "</body>", 1)
else:
    leg_out += LEGACY_BRIDGE
open(os.path.join(ASSETS, "video-legacy.html"), "w", encoding="utf-8").write(leg_out)
print("✓ video-legacy.html written:", len(leg_out), "bytes")

# ============================================================
# VIDEO WRAPPER (video.html)
# ============================================================
VIDEO_WRAPPER = r'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>SW StarRemover - Videos</title>
<style>
:root{
  --bg:transparent; --surface:rgba(255,255,255,.045); --surface2:rgba(255,255,255,.08);
  --border:rgba(255,255,255,.11); --text:#eef1f7; --muted:#8b95ab; --accent:#7c5cff;
  --accent2:#37b8ff; --ok:#4ade80; --warn:#ffb020; --danger:#ff6b6b;
  --ease:cubic-bezier(.4,0,.2,1);
}
:root[data-theme="light"]{
  --surface:rgba(255,255,255,.82); --surface2:rgba(12,20,40,.04);
  --border:rgba(12,20,40,.14); --text:#0d1220; --muted:#5f6a80;
  --accent:#5b3df5; --accent2:#0ea5e9; --ok:#16a34a; --warn:#c2740a; --danger:#dc2626;
}
*{box-sizing:border-box}
body{margin:0;background:transparent;color:var(--text);font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-size:15px;line-height:1.5}
.wrap{padding:0 0 14px 0}
.status-bar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 14px;border:1px solid var(--border);background:var(--surface);border-radius:14px;margin-bottom:12px;font-size:.82rem;color:var(--muted)}
.status-bar b{color:var(--text)}
.badge{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;border:1px solid var(--border);background:var(--surface2);font-size:.75rem;font-weight:700;color:var(--text)}
.badge.ok{color:var(--ok);border-color:rgba(74,222,128,.35);background:rgba(74,222,128,.1)}
.badge.warn{color:var(--warn);border-color:rgba(255,176,32,.35);background:rgba(255,176,32,.1)}
.badge.err{color:var(--danger);border-color:rgba(255,107,107,.35);background:rgba(255,107,107,.1)}
.legacy-frame{width:100%;border:0;display:block;background:transparent;min-height:220px}
.compare-card{margin-top:16px;padding:14px;border-radius:18px;border:1px solid var(--border);background:var(--surface);box-shadow:0 12px 34px rgba(0,0,0,.3);animation:rise .3s var(--ease)}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.compare-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap}
.compare-name{font-weight:700;font-size:.92rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:65%}
.vcmp{position:relative;border-radius:14px;overflow:hidden;background:#000;line-height:0;box-shadow:inset 0 0 0 1px var(--border)}
.vcmp video{display:block;width:100%;height:auto}
.vcmp .v-after{position:absolute;inset:0;clip-path:inset(0 0 0 var(--pos,50%))}
.vcmp .v-after video{position:absolute;inset:0;width:100%;height:100%;object-fit:fill}
.vcmp .v-handle{position:absolute;top:0;bottom:0;left:var(--pos,50%);width:2px;background:#fff;transform:translateX(-1px);box-shadow:0 0 0 1px rgba(0,0,0,.4),0 0 16px rgba(255,255,255,.5);pointer-events:none}
.vcmp .v-lbl{position:absolute;top:10px;font-size:.68rem;font-weight:800;text-transform:uppercase;letter-spacing:.06em;padding:4px 9px;border-radius:999px;background:rgba(0,0,0,.6);color:#fff;pointer-events:none}
.vcmp .v-lbl.l{left:10px}.vcmp .v-lbl.r{right:10px}
.vslider{width:100%;margin:10px 0 4px;accent-color:var(--accent)}
.actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:42px;padding:10px 16px;border-radius:12px;border:1px solid var(--border);background:var(--surface2);color:var(--text);font-weight:700;font-size:.88rem;cursor:pointer;text-decoration:none;transition:all .18s var(--ease)}
.btn:hover{background:rgba(255,255,255,.13);transform:translateY(-1px)}
.btn.primary{border-color:transparent;color:#fff;background:linear-gradient(135deg,var(--accent),var(--accent2));box-shadow:0 8px 24px -10px var(--accent)}
.btn.sm{min-height:36px;padding:7px 12px;font-size:.82rem;border-radius:10px}
.btn:disabled{opacity:.45;cursor:not-allowed}
.note{font-size:.78rem;color:var(--muted);margin:8px 2px 0}
</style>
</head>
<body>
<div class="wrap">
  <div class="status-bar">
    <span>Engine: <b>Mediabunny Legacy + SW Transcode</b></span>
    <span id="queueBadge" class="badge">Ready</span>
  </div>
  <iframe id="legacyFrame" class="legacy-frame" src="video-legacy.html" title="Video engine"></iframe>
  <div id="compareHost"></div>
</div>
<script>
(function(){
  const ENGINE='video';
  const legacy = document.getElementById('legacyFrame');
  const compareHost = document.getElementById('compareHost');
  const queueBadge = document.getElementById('queueBadge');

  let settings = { preset:'gemini', videoFormat:'mp4', videoRes:'original', videoSpeed:'normal',
    trimStart:0, trimEnd:0, exifScrub:true, keepScreenOn:true, autoHistory:true,
    aiInpaintLevel:0, aiUpscale:1, saveFolder:'movies', lang:'en', customMask:null, regionLock:'auto' };

  let trackedFiles = [];
  let doneCount = 0;
  let keepTimer = null;
  let MB_READY = null;
  let mbLoaded = false;

  function post(msg){ try{ window.parent.postMessage(msg,'*'); }catch(e){} }
  function toast(t){ post({type:'sw-toast', text:t}); }
  function setQueue(text, cls){ queueBadge.textContent=text; queueBadge.className='badge '+(cls||''); }

  function keepAwake(on){
    if(!settings.keepScreenOn) return;
    post({type:'sw-keep-awake', engine:ENGINE, on:on});
    clearTimeout(keepTimer);
    if(on) keepTimer=setTimeout(()=>post({type:'sw-keep-awake', engine:ENGINE, on:false}), 15*60*1000);
  }

  async function saveBlobChunked(blob, filename, folder){
    if(window.Android && window.Android.startFile){
      const CHUNK=256*1024;
      const buf=await blob.arrayBuffer();
      const bytes=new Uint8Array(buf);
      window.Android.startFile(filename, blob.type||'application/octet-stream', bytes.length, folder||'movies');
      for(let i=0;i<bytes.length;i+=CHUNK){
        const slice=bytes.subarray(i,Math.min(i+CHUNK,bytes.length));
        let bin='';
        for(let j=0;j<slice.length;j++) bin+=String.fromCharCode(slice[j]);
        window.Android.appendChunk(btoa(bin));
        if(i%(1024*1024)<CHUNK) await new Promise(r=>setTimeout(r,0));
      }
      window.Android.finishFile();
      return true;
    }
    const a=document.createElement('a'); const url=URL.createObjectURL(blob);
    a.href=url; a.download=filename; document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(()=>URL.revokeObjectURL(url),5000);
    return true;
  }

  // Load MB bundle (extracted from original video engine)
  async function ensureMB(){
    if(MB_READY) return MB_READY;
    MB_READY = (async()=>{
      try{
        const txt = await (await fetch('mb.js')).text();
        try { (0,eval)(txt); } catch(e) { console.warn('MB eval error', e); }
        if(window.MB || (typeof MB !== 'undefined')) { mbLoaded = true; return window.MB || MB; }
      }catch(e){ console.warn('MB load failed', e); }
      return null;
    })();
    return MB_READY;
  }

  function pickOutFmt(MB, webm){
    const F = webm ? (MB.WebMOutputFormat || MB.WEBM) : (MB.Mp4OutputFormat || MB.MP4);
    try { return new F(); } catch(e) { return F; }
  }
  function makeVideoSource(MB, codec, bitrate, w, h){
    const opts = [
      { codec, bitrate, width:w, height:h, framerate:30 },
      { codec, bitrate, width:w, height:h },
      { codec, bitrate },
      { codec }
    ];
    for(const o of opts){ try{ return new MB.VideoSampleSource(o); }catch(e){} }
    return null;
  }
  function makeSample(MB, canvas, t, dur){
    const V = MB.VideoSample;
    const attempts = [
      ()=> new V(canvas, { timestamp:t, duration:dur }),
      ()=> new V(canvas, { timestamp:t }),
      ()=> new V(canvas)
    ];
    for(const fn of attempts){ try{ const s=fn(); if(s) return s; }catch(e){} }
    return null;
  }
  function drawSampleToCtx(sample, ctx, w, h){
    try{ if(typeof sample.draw==='function'){ sample.draw(ctx,0,0,w,h); return true; } }catch(e){}
    try{ if(typeof sample.toCanvas==='function'){ const c=sample.toCanvas(); ctx.drawImage(c,0,0,w,h); return true; } }catch(e){}
    try{ if(sample.image){ ctx.drawImage(sample.image,0,0,w,h); return true; } }catch(e){}
    try{ if(typeof sample.toVideoFrame==='function'){ const vf=sample.toVideoFrame(); ctx.drawImage(vf,0,0,w,h); vf.close&&vf.close(); return true; } }catch(e){}
    return false;
  }

  // ===== GIF encoder (uniform 6x6x6 palette) =====
  function buildGifPaletteLut(){
    const lut=new Uint8Array(32768);
    const pal=[];
    for(let r=0;r<6;r++) for(let g=0;g<6;g++) for(let b=0;b<6;b++) pal.push([r*51,g*51,b*51]);
    for(let r=0;r<32;r++) for(let g=0;g<32;g++) for(let b=0;b<32;b++){
      const rr=Math.round(r*255/31), gg=Math.round(g*255/31), bb=Math.round(b*255/31);
      let best=0, bd=1e9;
      for(let i=0;i<216;i++){
        const p=pal[i];
        const d=(rr-p[0])**2+(gg-p[1])**2+(bb-p[2])**2;
        if(d<bd){ bd=d; best=i; }
      }
      lut[(r<<10)|(g<<5)|b]=best;
    }
    return {lut,pal};
  }
  function lzwEncode(indices, minCodeSize){
    const clearCode=1<<minCodeSize;
    const eoiCode=clearCode+1;
    let codeSize=minCodeSize+1;
    let nextCode=eoiCode+1;
    const dict=new Map();
    const out=[];
    let cur=0, curBits=0;
    function emit(code, size){
      cur |= code << curBits;
      curBits += size;
      while(curBits>=8){
        out.push(cur & 255);
        cur >>>= 8;
        curBits -= 8;
      }
    }
    emit(clearCode, codeSize);
    let prefix = indices[0];
    for(let i=1;i<indices.length;i++){
      const k=indices[i];
      const key=(prefix<<8)|k;
      if(dict.has(key)){ prefix=dict.get(key); }
      else {
        emit(prefix, codeSize);
        if(nextCode < 4096){
          dict.set(key, nextCode++);
          if(nextCode === (1<<codeSize) && codeSize<12) codeSize++;
        } else {
          emit(clearCode, codeSize);
          dict.clear();
          codeSize=minCodeSize+1;
          nextCode=eoiCode+1;
        }
        prefix=k;
      }
    }
    emit(prefix, codeSize);
    emit(eoiCode, codeSize);
    if(curBits>0) out.push(cur & 255);
    const block=[];
    for(let i=0;i<out.length;i+=255){
      const chunk=out.slice(i,i+255);
      block.push(chunk.length, ...chunk);
    }
    block.push(0);
    return block;
  }
  function encodeGif(frames, w, h, delayCs){
    const {lut} = buildGifPaletteLut();
    const bytes=[];
    function pushStr(s){ for(let i=0;i<s.length;i++) bytes.push(s.charCodeAt(i)); }
    function push16(v){ bytes.push(v&255, (v>>8)&255); }
    pushStr('GIF89a');
    push16(w); push16(h);
    bytes.push(0xF7, 0, 0); // global palette 256 colors
    for(let r=0;r<6;r++) for(let g=0;g<6;g++) for(let b=0;b<6;b++){ bytes.push(r*51,g*51,b*51); }
    for(let i=216;i<256;i++) bytes.push(0,0,0);
    for(const fr of frames){
      // frame indices already mapped to 0..215
      // Graphic Control Extension
      bytes.push(0x21, 0xF9, 4, 0x04, delayCs & 255, (delayCs>>8)&255, 0, 0);
      // Image Descriptor
      bytes.push(0x2C, 0,0,0,0);
      push16(w); push16(h);
      bytes.push(0);
      bytes.push(8); // LZW min code size
      const lzw=lzwEncode(fr, 8);
      for(const b of lzw) bytes.push(b);
    }
    bytes.push(0x3B);
    return new Blob([new Uint8Array(bytes)], {type:'image/gif'});
  }

  async function makeGifFromVideo(file, MB, settings){
    const input = new MB.Input({ formats:[MB.MP4, MB.WEBM, MB.QTFF].filter(Boolean), source:new MB.BlobSource(file) });
    const track = await Promise.resolve(input.getPrimaryVideoTrack ? input.getPrimaryVideoTrack() : (input.getVideoTracks ? input.getVideoTracks()[0] : null));
    if(!track) throw new Error('No video track');
    const duration = track.duration || 10;
    const trimStart = Math.max(0, Number(settings.trimStart)||0);
    let trimEnd = Number(settings.trimEnd)||0;
    if(!trimEnd || trimEnd<=trimStart) trimEnd = duration;
    trimEnd = Math.min(trimEnd, duration);
    const maxW = 480;
    const scale = Math.min(1, maxW / (track.displayWidth || track.width || 640));
    const w = Math.max(2, Math.round((track.displayWidth||track.width||640)*scale));
    const h = Math.max(2, Math.round((track.displayHeight||track.height||360)*scale));
    const fps = 8;
    const step = 1/fps;
    const {lut} = buildGifPaletteLut();
    const frames = [];
    const canvas = new OffscreenCanvas ? new OffscreenCanvas(w,h) : document.createElement('canvas');
    canvas.width=w; canvas.height=h;
    const ctx = canvas.getContext('2d', {willReadFrequently:true});
    const sink = new MB.VideoSampleSink(track);
    const iter = sink.samples ? sink.samples() : sink;
    let lastT = -999;
    for await (const sample of iter){
      const t = sample.timestamp;
      if(t < trimStart){ sample.close && sample.close(); continue; }
      if(t > trimEnd){ sample.close && sample.close(); break; }
      if(t - lastT < step - 1e-3){ sample.close && sample.close(); continue; }
      lastT = t;
      const ok = drawSampleToCtx(sample, ctx, w, h);
      sample.close && sample.close();
      if(!ok) continue;
      const img = ctx.getImageData(0,0,w,h).data;
      const idx = new Uint8Array(w*h);
      for(let i=0;i<w*h;i++){
        const r=img[i*4]>>3, g=img[i*4+1]>>3, b=img[i*4+2]>>3;
        idx[i]=lut[(r<<10)|(g<<5)|b];
      }
      frames.push(idx);
      if(frames.length >= fps*15) break; // cap 15 sec
    }
    if(!frames.length) throw new Error('No frames for GIF');
    return encodeGif(frames, w, h, Math.round(100/fps));
  }

  // ===== MB video pipeline (transcode and/or frame processing) =====
  async function processVideoMB(file, settings, frameHook){
    const MB = await ensureMB();
    if(!MB) throw new Error('Mediabunny not available');

    const input = new MB.Input({ formats:[MB.MP4, MB.WEBM, MB.QTFF].filter(Boolean), source:new MB.BlobSource(file) });
    const videoTrack = await Promise.resolve(input.getPrimaryVideoTrack ? input.getPrimaryVideoTrack() : (input.getVideoTracks ? input.getVideoTracks()[0] : null));
    if(!videoTrack) throw new Error('No video track');
    const audioTrack = await Promise.resolve(input.getPrimaryAudioTrack ? input.getPrimaryAudioTrack() : null);

    const srcW = videoTrack.displayWidth || videoTrack.width || 640;
    const srcH = videoTrack.displayHeight || videoTrack.height || 360;
    let outW=srcW, outH=srcH;
    if(settings.videoRes==='1080'){ const k=Math.min(1, 1920/srcW, 1080/srcH); outW=Math.round(srcW*k); outH=Math.round(srcH*k); }
    else if(settings.videoRes==='720'){ const k=Math.min(1, 1280/srcW, 720/srcH); outW=Math.round(srcW*k); outH=Math.round(srcH*k); }
    else if(settings.videoRes==='50'){ outW=Math.round(srcW/2); outH=Math.round(srcH/2); }

    const wantWebm = settings.videoFormat==='webm';
    const codec = wantWebm ? 'vp9' : 'avc';
    const bitrate = Math.min(30000000, Math.max(4000000, Math.round(outW*outH*30*0.16)));

    const outFmt = pickOutFmt(MB, wantWebm);
    const target = new MB.BufferTarget();
    const output = new MB.Output({ format: outFmt, target });
    const vs = makeVideoSource(MB, codec, bitrate, outW, outH);
    if(!vs) throw new Error('Cannot create VideoSampleSource');
    try { output.addVideoTrack(vs, { frameRate:30 }); } catch(e) { output.addVideoTrack(vs); }

    let as = null;
    if(audioTrack){
      try { as = new MB.EncodedAudioPacketSource(audioTrack.codec); } catch(e) {
        try { as = new MB.EncodedAudioPacketSource({ codec: audioTrack.codec }); } catch(e2) {}
      }
      if(as){ try { output.addAudioTrack(as); } catch(e) {} }
    }

    await output.start();

    const canvas = new OffscreenCanvas ? new OffscreenCanvas(outW,outH) : document.createElement('canvas');
    canvas.width=outW; canvas.height=outH;
    const ctx = canvas.getContext('2d', {willReadFrequently:true});

    const duration = videoTrack.duration || 0;
    const trimStart = Math.max(0, Number(settings.trimStart)||0);
    let trimEnd = Number(settings.trimEnd)||0;
    if(!trimEnd || trimEnd<=trimStart) trimEnd = duration || 1e9;
    trimEnd = duration ? Math.min(trimEnd, duration) : trimEnd;

    const speed = settings.videoSpeed || 'normal';
    const minDelta = speed==='turbo' ? 1/10 : (speed==='fast' ? 1/15 : 0);
    let lastT = -999;

    const sink = new MB.VideoSampleSink(videoTrack);
    const iter = sink.samples ? sink.samples() : sink;
    let count=0;
    for await (const sample of iter){
      const t = sample.timestamp;
      if(t < trimStart){ sample.close && sample.close(); continue; }
      if(t > trimEnd){ sample.close && sample.close(); break; }
      if(minDelta>0 && (t - lastT) < minDelta - 1e-3){ sample.close && sample.close(); continue; }
      lastT = t;

      const ok = drawSampleToCtx(sample, ctx, outW, outH);
      const dur = sample.duration || (1/30);
      sample.close && sample.close();
      if(!ok) continue;

      if(frameHook){
        try { frameHook(canvas, ctx, t); } catch(e) {}
      }

      const ns = makeSample(MB, canvas, t, dur);
      if(!ns) throw new Error('Cannot create VideoSample from canvas');
      await Promise.resolve(vs.add(ns));
      ns.close && ns.close();
      count++;
    }

    // copy audio packets (best-effort)
    if(as && audioTrack){
      try{
        const asink = new MB.EncodedPacketSink(audioTrack);
        const aiter = asink.packets ? asink.packets() : asink;
        for await (const pkt of aiter){
          const pt = pkt.timestamp || 0;
          if(pt < trimStart) continue;
          if(pt > trimEnd) break;
          await Promise.resolve(as.add(pkt));
        }
      }catch(e){ console.warn('Audio copy skipped', e); }
    }

    await output.finalize();
    const buffer = target.buffer;
    if(!buffer) throw new Error('Empty output buffer');
    return { blob: new Blob([buffer], {type: wantWebm?'video/webm':'video/mp4'}), mime: wantWebm?'video/webm':'video/mp4', ext: wantWebm?'webm':'mp4', frames:count };
  }

  async function transcodeVideo(blob, originalName, settings){
    const MB = await ensureMB();
    if(!MB) return { blob, ext:'mp4', mime:'video/mp4', note:'MB unavailable' };
    if(settings.videoFormat==='gif'){
      try{
        const gif = await makeGifFromVideo(blob, MB, settings);
        return { blob:gif, ext:'gif', mime:'image/gif', note:'GIF' };
      }catch(e){ console.warn('GIF failed', e); }
    }
    const need = settings.videoFormat!=='mp4' || settings.videoRes!=='original' ||
                 (Number(settings.trimStart)>0) || (Number(settings.trimEnd)>0) ||
                 settings.videoSpeed!=='normal';
    if(!need) return { blob, ext:'mp4', mime:'video/mp4', note:'original' };
    try{
      const res = await processVideoMB(blob, settings, null);
      return { blob:res.blob, ext:res.ext, mime:res.mime, note:'transcoded' };
    }catch(e){
      console.warn('Transcode failed', e);
      return { blob, ext:'mp4', mime:'video/mp4', note:'fallback' };
    }
  }

  async function makeVideoThumb(blob){
    return new Promise(resolve=>{
      const url=URL.createObjectURL(blob);
      const v=document.createElement('video');
      v.muted=true; v.playsInline=true; v.preload='metadata'; v.src=url;
      let done=false;
      const finish=()=>{
        if(done) return; done=true;
        try{
          const w=160, h=Math.max(1, Math.round((v.videoHeight||9)*160/(v.videoWidth||16)));
          const c=document.createElement('canvas'); c.width=w; c.height=h;
          c.getContext('2d').drawImage(v,0,0,w,h);
          const d=c.toDataURL('image/jpeg',0.7);
          URL.revokeObjectURL(url);
          resolve(d);
        }catch(e){ URL.revokeObjectURL(url); resolve(''); }
      };
      v.onloadeddata=()=>{ try{ v.currentTime=0.1; }catch(e){ finish(); } };
      v.onseeked=finish;
      v.onerror=()=>{ URL.revokeObjectURL(url); resolve(''); };
      setTimeout(finish, 4000);
    });
  }

  function showCompare(origFile, outBlob, outName, origName){
    const card=document.createElement('div');
    card.className='compare-card';
    card.innerHTML =
      '<div class="compare-head">'+
        '<span class="compare-name"></span>'+
        '<span class="badge ok">Cleaned</span>'+
      '</div>'+
      '<div class="vcmp" style="--pos:50%">'+
        '<video class="v-orig" muted playsinline></video>'+
        '<div class="v-after"><video class="v-clean" controls playsinline></video></div>'+
        '<div class="v-handle"></div>'+
        '<span class="v-lbl l">Before</span><span class="v-lbl r">After</span>'+
      '</div>'+
      '<input class="vslider" type="range" min="0" max="100" value="50">'+
      '<div class="actions">'+
        '<button class="btn primary" data-act="save">Save Video</button>'+
        '<button class="btn sm" data-act="close">Close</button>'+
      '</div>'+
      '<p class="note">Drag the slider to compare. Video saved to your selected folder.</p>';
    card.querySelector('.compare-name').textContent = outName;
    const vcmp=card.querySelector('.vcmp');
    const origV=card.querySelector('.v-orig');
    const cleanV=card.querySelector('.v-clean');
    const slider=card.querySelector('.vslider');
    const origURL=URL.createObjectURL(origFile);
    const outURL=URL.createObjectURL(outBlob);
    origV.src=origURL; cleanV.src=outURL;
    slider.addEventListener('input',()=>{ vcmp.style.setProperty('--pos', slider.value+'%'); });
    cleanV.addEventListener('play',()=>{ try{ origV.currentTime=cleanV.currentTime; origV.play(); }catch(e){} });
    cleanV.addEventListener('pause',()=>{ try{ origV.pause(); }catch(e){} });
    cleanV.addEventListener('seeking',()=>{ try{ origV.currentTime=cleanV.currentTime; }catch(e){} });
    cleanV.addEventListener('timeupdate',()=>{ if(Math.abs(origV.currentTime-cleanV.currentTime)>0.25){ try{ origV.currentTime=cleanV.currentTime; }catch(e){} } });
    card.querySelector('[data-act="save"]').onclick=async()=>{
      const folder = settings.saveFolder==='downloads'?'downloads':'movies';
      await saveBlobChunked(outBlob, outName, folder);
      toast('Saved: '+outName);
    };
    card.querySelector('[data-act="close"]').onclick=()=>{ try{URL.revokeObjectURL(origURL);URL.revokeObjectURL(outURL);}catch(e){} card.remove(); };
    compareHost.prepend(card);
  }

  async function handleLegacyOutput(blob, filename){
    try{
      setQueue('Processing output...','warn');
      // find original file
      let orig = trackedFiles.find(f=>filename.startsWith(f.name.replace(/\.[^.]+$/,''))) || trackedFiles[doneCount] || trackedFiles[0] || null;

      let out = { blob, ext:'mp4', mime:'video/mp4', note:'original' };
      if(settings.videoFormat!=='mp4' || settings.videoRes!=='original' || Number(settings.trimStart)>0 || Number(settings.trimEnd)>0 || settings.videoSpeed!=='normal'){
        out = await transcodeVideo(blob, filename, settings);
      }
      const base = filename.replace(/\.[^.]+$/,'').replace(/-clean$/i,'');
      const finalName = base + '-SW-Clean.' + out.ext;

      // thumbnail + history
      const thumb = await makeVideoThumb(out.blob);
      if(settings.autoHistory){
        post({type:'sw-history-add', engine:ENGINE, kind:'video', name:finalName, blob:out.blob, thumb, size:out.blob.size});
      }

      // save (user clicked legacy Save)
      const folder = settings.saveFolder==='downloads'?'downloads':'movies';
      await saveBlobChunked(out.blob, finalName, folder);
      toast('Saved: '+finalName);

      if(orig) showCompare(orig, out.blob, finalName, orig.name);

      doneCount++;
      const total = Math.max(trackedFiles.length, doneCount);
      setQueue('Done '+doneCount+' / '+total, 'ok');
      if(doneCount >= trackedFiles.length) keepAwake(false);
    }catch(err){
      console.error(err);
      toast('Output failed: '+(err&&err.message?err.message:err));
    }
  }

  function attachLegacyDoc(){
    try{
      const doc = legacy.contentDocument;
      if(!doc) return;
      const win = legacy.contentWindow;
      // theme/lang apply
      try{ win.postMessage({type:'sw-theme', theme:document.documentElement.dataset.theme||'dark'}, '*'); }catch(e){}

      // track input change in capture phase
      doc.addEventListener('change', e=>{
        const inp = e.target;
        if(inp && inp.type==='file' && inp.files && inp.files.length){
          trackedFiles = Array.from(inp.files);
          doneCount = 0;
          setQueue('Queue: '+trackedFiles.length+' file(s)','warn');
          keepAwake(true);
        }
      }, true);

      // intercept anchor downloads (Save buttons)
      const handleClick = e=>{
        const a = e.target && e.target.closest ? e.target.closest('a[download]') : null;
        if(!a) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        (async()=>{
          try{
            const r = await fetch(a.href);
            const blob = await r.blob();
            await handleLegacyOutput(blob, a.download || 'video-clean.mp4');
          }catch(err){
            console.error(err);
            toast('Could not capture output');
          }
        })();
      };
      doc.addEventListener('click', handleClick, true);

      // override prototype click inside legacy window
      try{
        const A = win.HTMLAnchorElement;
        if(A && !A.prototype.__swPatched){
          const orig = A.prototype.click;
          A.prototype.click = function(){
            if(this.download && this.href){
              (async()=>{
                try{
                  const r=await fetch(this.href);
                  const blob=await r.blob();
                  await handleLegacyOutput(blob, this.download||'video-clean.mp4');
                }catch(e){}
              })();
              return;
            }
            return orig.apply(this, arguments);
          };
          A.prototype.__swPatched = true;
        }
      }catch(e){}
    }catch(e){ console.warn('legacy attach failed', e); }
  }

  legacy.addEventListener('load', ()=>{
    attachLegacyDoc();
    post({type:'sw-height', engine:ENGINE, height: Math.max(400, document.body.scrollHeight+30)});
  });

  window.addEventListener('message', ev=>{
    const d=ev.data||{};
    if(d.type==='sw-height' && d.engine==='video-legacy'){
      if(d.height>180) legacy.style.height = d.height + 'px';
      scheduleHeight();
    }
    if(d.type==='sw-theme'){ document.documentElement.dataset.theme=d.theme;
      try{ legacy.contentWindow.postMessage({type:'sw-theme', theme:d.theme},'*'); }catch(e){} }
    if(d.type==='sw-settings'){ settings=Object.assign(settings, d.settings||{}); }
    if(d.type==='sw-lang'){ settings.lang=d.lang;
      try{ legacy.contentWindow.postMessage({type:'sw-lang', lang:d.lang},'*'); }catch(e){} }
    if(d.type==='sw-open-files'){
      (async()=>{
        try{
          const doc=legacy.contentDocument, win=legacy.contentWindow;
          if(!doc) return;
          const input=doc.getElementById('file')||doc.querySelector('input[type=file]');
          if(!input){ toast('Video input not found'); return; }
          const files=[];
          for(const it of (d.files||[])){
            try{
              const r=await fetch(it.url); const b=await r.blob();
              files.push(new File([b], it.name||('video_'+files.length), {type:it.type||b.type}));
            }catch(e){}
          }
          if(!files.length) return;
          const dt=new DataTransfer();
          for(const f of files) dt.items.add(f);
          input.files=dt.files;
          trackedFiles=files; doneCount=0;
          setQueue('Queue: '+files.length+' file(s)','warn');
          keepAwake(true);
          input.dispatchEvent(new Event('change',{bubbles:true}));
        }catch(e){ toast('Shared video failed'); }
      })();
    }
  });

  function postHeight(){
    try{
      let h = document.body.scrollHeight;
      const lh = parseInt(legacy.style.height||'0',10)||0;
      h = Math.max(h, lh + 90);
      post({type:'sw-height', engine:ENGINE, height: h + 24});
    }catch(e){}
  }
  let rt=null;
  function scheduleHeight(){ clearTimeout(rt); rt=setTimeout(postHeight,80); }
  window.addEventListener('DOMContentLoaded',()=>{
    postHeight(); setTimeout(postHeight,500);
    try{
      if(window.ResizeObserver){
        new ResizeObserver(scheduleHeight).observe(document.documentElement);
        if(document.body) new ResizeObserver(scheduleHeight).observe(document.body);
      }
      if(window.MutationObserver && document.body){
        new MutationObserver(scheduleHeight).observe(document.body,{childList:true,subtree:true,attributes:true});
      }
    }catch(e){}
  });
  setInterval(postHeight, 1300);
})();
</script>
</body>
</html>
'''
open(os.path.join(ASSETS, "video.html"), "w", encoding="utf-8").write(VIDEO_WRAPPER)
print("✓ video.html wrapper written:", len(VIDEO_WRAPPER), "bytes")

# ============================================================
# SHELL index.html
# ============================================================
SHELL = r'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>SW StarRemover — Ultimate All-in-One</title>
<meta name="theme-color" content="#0a0b10">
<style>
:root{
  --bg:#0a0b10; --glow1:rgba(124,92,255,.22); --glow2:rgba(55,184,255,.15);
  --surface:rgba(255,255,255,.045); --surface2:rgba(255,255,255,.08); --surface3:rgba(255,255,255,.13);
  --border:rgba(255,255,255,.09); --border2:rgba(255,255,255,.18);
  --text:#eef1f7; --text2:#b9c2d4; --muted:#8b95ab;
  --accent:#7c5cff; --accent2:#37b8ff; --gold:#ffc457; --ok:#4ade80; --warn:#ffb020; --danger:#ff6b6b;
  --radius:22px; --radius-sm:14px; --shadow:0 24px 70px rgba(0,0,0,.55); --shadow-sm:0 8px 24px rgba(0,0,0,.3);
  --ease:cubic-bezier(.4,0,.2,1); color-scheme:dark;
}
:root[data-theme="light"]{
  --bg:#f5f7fc; --glow1:rgba(124,92,255,.16); --glow2:rgba(55,184,255,.14);
  --surface:rgba(255,255,255,.82); --surface2:rgba(12,20,40,.04); --surface3:rgba(12,20,40,.08);
  --border:rgba(12,20,40,.1); --border2:rgba(12,20,40,.22);
  --text:#0d1220; --text2:#354059; --muted:#5f6a80;
  --accent:#5b3df5; --accent2:#0ea5e9; --gold:#d99b12; --ok:#16a34a; --warn:#c2740a; --danger:#dc2626;
  --shadow:0 24px 60px rgba(20,30,60,.14); --shadow-sm:0 6px 18px rgba(20,30,60,.09); color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;min-height:100svh;
  background:
    radial-gradient(1000px 700px at 82% -10%, var(--glow1), transparent 60%),
    radial-gradient(850px 650px at 8% 110%, var(--glow2), transparent 58%), var(--bg);
  background-attachment:fixed; color:var(--text);
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Inter,Roboto,sans-serif;
  font-size:16px;line-height:1.55;-webkit-font-smoothing:antialiased;overflow-x:hidden;}
button,input,select{font:inherit;color:inherit}
[hidden]{display:none!important}
.wrap{max-width:940px;margin:0 auto;padding:0 16px 80px}

.topbar{position:sticky;top:0;z-index:60;display:flex;align-items:center;justify-content:space-between;gap:10px;
  padding:10px 16px;margin:0 -16px 4px;background:color-mix(in srgb,var(--bg) 84%,transparent);
  backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);border-bottom:1px solid var(--border);}
.brand{display:flex;align-items:center;gap:10px;font-weight:850;letter-spacing:-.02em;font-size:1rem;min-width:0}
.brand .logo{width:36px;height:36px;display:grid;place-items:center;border-radius:11px;
  background:linear-gradient(140deg,var(--accent),var(--accent2));box-shadow:0 8px 22px -8px var(--accent);flex:none}
.brand .logo svg{width:19px;height:19px;fill:#fff}
.brand span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brand small{display:block;font-weight:500;font-size:.68rem;color:var(--muted);line-height:1.1}
.top-actions{display:flex;align-items:center;gap:6px;flex:none}
.icon-btn{width:40px;height:40px;border-radius:12px;border:1px solid var(--border);background:var(--surface);
  display:grid;place-items:center;cursor:pointer;transition:all .2s var(--ease);}
.icon-btn:hover{background:var(--surface2);border-color:var(--border2)}
.icon-btn:active{transform:scale(.94)}
.icon-btn svg{width:19px;height:19px;fill:none;stroke:var(--text2);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.lang-btn{min-width:44px;height:40px;border-radius:12px;border:1px solid var(--border);background:var(--surface);
  font-weight:800;font-size:.78rem;cursor:pointer;color:var(--text2);}
.lang-btn:hover{background:var(--surface2)}
:root[data-theme="dark"] .icon-sun{display:block}
:root[data-theme="dark"] .icon-moon{display:none}
:root[data-theme="light"] .icon-sun{display:none}
:root[data-theme="light"] .icon-moon{display:block}

.hero{padding:20px 0 16px;text-align:center}
.hero h1{font-size:clamp(1.9rem,6.8vw,3rem);line-height:1.05;font-weight:850;letter-spacing:-.035em;margin:0 0 10px}
.hero h1 .grad{background:linear-gradient(100deg,var(--accent),var(--accent2) 55%,var(--gold));
  -webkit-background-clip:text;background-clip:text;color:transparent}
.hero h1 .spark{display:inline-block;width:.58em;height:.58em;vertical-align:.06em;margin-left:.05em;animation:spin 9s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.hero p{color:var(--muted);margin:0 auto;max-width:40em;font-size:.95rem}
.chips{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:14px}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:.75rem;font-weight:650;padding:6px 12px;border-radius:999px;
  border:1px solid var(--border);background:var(--surface);color:var(--text2)}
.chip svg{width:12px;height:12px;fill:none;stroke:var(--ok);stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}

.tabs-wrap{display:flex;justify-content:center;margin:0 0 18px;overflow-x:auto;padding-bottom:4px}
.tabs{display:flex;gap:4px;padding:5px;background:var(--surface);border:1px solid var(--border);border-radius:999px}
.tab{border:0;background:transparent;cursor:pointer;padding:9px 18px;border-radius:999px;font-weight:700;font-size:.88rem;
  color:var(--muted);transition:all .22s var(--ease);display:flex;align-items:center;gap:6px;white-space:nowrap;position:relative}
.tab svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.tab[aria-selected="true"]{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;box-shadow:0 8px 24px -8px var(--accent)}
.tab:hover:not([aria-selected="true"]){color:var(--text)}
.tab .badge-count{position:absolute;top:-2px;right:-2px;min-width:18px;height:18px;border-radius:999px;background:var(--gold);color:#111;
  font-size:.65rem;font-weight:800;display:grid;place-items:center;padding:0 4px}

.panel{position:relative}
.engine-frame{width:100%;border:0;display:block;background:transparent;min-height:220px}

/* Settings */
.settings-grid{display:flex;flex-direction:column;gap:14px}
.set-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow-sm)}
.set-title{font-weight:800;font-size:.95rem;margin:0 0 10px;display:flex;align-items:center;gap:8px}
.set-title svg{width:17px;height:17px;fill:none;stroke:var(--accent);stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid var(--border);font-size:.9rem}
.row:last-child{border-bottom:0}
.row label{color:var(--text2)}
.row .hint{color:var(--muted);font-size:.78rem;margin-top:2px}
select,input[type=number],input[type=text]{background:var(--surface2);border:1px solid var(--border);border-radius:10px;padding:8px 10px;color:var(--text);font-size:.86rem;min-width:120px}
select:focus,input:focus{outline:2px solid var(--accent);outline-offset:1px}
input[type=range]{accent-color:var(--accent);width:120px}
.switch{position:relative;width:46px;height:26px;flex:none}
.switch input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer;z-index:2}
.switch i{position:absolute;inset:0;border-radius:999px;background:var(--surface3);border:1px solid var(--border);transition:.2s}
.switch i::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:.2s}
.switch input:checked + i{background:linear-gradient(135deg,var(--accent),var(--accent2));border-color:transparent}
.switch input:checked + i::after{transform:translateX(20px)}
.file-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:9px 14px;border-radius:12px;border:1px solid var(--border);
  background:var(--surface2);font-weight:700;font-size:.84rem;cursor:pointer}
.file-btn:hover{background:var(--surface3)}
.mask-status{font-size:.8rem;color:var(--ok);margin-top:6px}
.about-list{margin:0;padding-left:18px;color:var(--text2);font-size:.86rem;line-height:1.8}
.version-pill{display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:999px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-size:.75rem;font-weight:800}

/* History */
.history-toolbar{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;flex-wrap:wrap}
.history-empty{padding:40px 18px;text-align:center;color:var(--muted);border:2px dashed var(--border);border-radius:var(--radius);background:var(--surface)}
.history-list{display:flex;flex-direction:column;gap:12px}
.h-item{display:flex;gap:12px;align-items:center;background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:12px;box-shadow:var(--shadow-sm)}
.h-thumb{width:78px;height:78px;border-radius:12px;overflow:hidden;background:#000;flex:none;display:grid;place-items:center}
.h-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.h-thumb .kind{font-size:.68rem;font-weight:800;color:#fff;background:rgba(0,0,0,.6);padding:2px 7px;border-radius:999px}
.h-meta{flex:1;min-width:0}
.h-name{font-weight:700;font-size:.9rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.h-sub{color:var(--muted);font-size:.78rem;margin-top:2px}
.h-actions{display:flex;gap:6px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:40px;padding:9px 14px;border-radius:11px;border:1px solid var(--border);
  background:var(--surface2);color:var(--text);font-weight:700;font-size:.82rem;cursor:pointer;transition:all .18s var(--ease)}
.btn:hover{background:var(--surface3);transform:translateY(-1px)}
.btn.primary{border-color:transparent;color:#fff;background:linear-gradient(135deg,var(--accent),var(--accent2));box-shadow:0 8px 22px -10px var(--accent)}
.btn.sm{min-height:34px;padding:6px 10px;font-size:.76rem;border-radius:9px}
.btn.danger{color:var(--danger);border-color:rgba(255,107,107,.3);background:rgba(255,107,107,.08)}
.btn:disabled{opacity:.45;cursor:not-allowed}

.foot{margin-top:44px;padding-top:20px;border-top:1px solid var(--border);color:var(--muted);font-size:.82rem;line-height:1.7}
.foot p{margin:0 0 6px}
.foot strong{color:var(--text2)}

#toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(20px);background:rgba(15,18,28,.95);color:#fff;
  border:1px solid var(--border2);padding:10px 18px;border-radius:999px;font-size:.86rem;font-weight:650;opacity:0;pointer-events:none;
  transition:all .25s var(--ease);z-index:999;box-shadow:var(--shadow);max-width:88vw;text-align:center}
#toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

dialog{border:1px solid var(--border);border-radius:var(--radius);padding:14px;background:var(--bg);color:var(--text);max-width:min(94vw,780px);box-shadow:var(--shadow)}
dialog::backdrop{background:rgba(6,8,16,.82);backdrop-filter:blur(4px)}
dialog .d-media{max-width:100%;max-height:74svh;border-radius:12px;display:block;margin:0 auto}
dialog p{margin:12px 4px 8px;font-size:.85rem;color:var(--muted);text-align:center}

/* splash overlay */
#splash{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:linear-gradient(135deg,#7c5cff,#37b8ff);transition:opacity .55s var(--ease),visibility .55s}
#splash.hide{opacity:0;visibility:hidden}
#splash .s-inner{display:flex;flex-direction:column;align-items:center;gap:14px;color:#fff}
#splash svg{width:78px;height:78px;fill:#fff;animation:pulse 1.2s ease-in-out infinite alternate}
#splash b{font-size:1.5rem;letter-spacing:-.02em}
#splash span{font-size:.82rem;opacity:.85}
@keyframes pulse{from{transform:scale(.92)}to{transform:scale(1.06)}}

@media (max-width:560px){
  .hero{padding:14px 0 12px}
  .tab{padding:8px 13px;font-size:.82rem}
  .row{font-size:.85rem}
  select,input[type=number]{min-width:100px}
  .h-item{flex-wrap:wrap}
  .h-actions{width:100%;justify-content:flex-end}
}
@media (prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;transition-duration:.01ms!important}}
</style>
</head>
<body>

<div id="splash">
  <div class="s-inner">
    <svg viewBox="0 0 24 24"><path d="M12 1C12.9 8 16 11.1 23 12 16 12.9 12.9 16 12 23 11.1 16 8 12.9 1 12 8 11.1 11.1 8 12 1Z"/></svg>
    <b>SW StarRemover</b>
    <span>Ultimate All-in-One · v2.0 Nebula</span>
  </div>
</div>

<div class="wrap">
  <header class="topbar">
    <div class="brand">
      <span class="logo" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 1C12.9 8 16 11.1 23 12 16 12.9 12.9 16 12 23 11.1 16 8 12.9 1 12 8 11.1 11.1 8 12 1Z"/></svg></span>
      <span>SW StarRemover<small id="brandSub">Gemini watermark cleaner</small></span>
    </div>
    <div class="top-actions">
      <button class="lang-btn" id="langBtn" title="Language">EN</button>
      <button class="icon-btn" id="themeBtn" aria-label="Toggle theme">
        <svg class="icon-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.2 4.2l1.6 1.6M18.2 18.2l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.2 19.8l1.6-1.6M18.2 5.8l1.6-1.6"/></svg>
        <svg class="icon-moon" viewBox="0 0 24 24"><path d="M20.5 14.3A8.6 8.6 0 1 1 9.7 3.5a6.9 6.9 0 0 0 10.8 10.8Z"/></svg>
      </button>
    </div>
  </header>

  <section class="hero">
    <h1><span data-i18n="h1a">Remove the Gemini</span> <span class="grad" data-i18n="h1b">star</span><svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0C12.9 7.2 16.8 11.1 24 12 16.8 12.9 12.9 16.8 12 24 11.1 16.8 7.2 12.9 0 12 7.2 11.1 11.1 7.2 12 0Z" fill="var(--gold)"/></svg></h1>
    <p data-i18n="heroSub">Clean the sparkle mark from your own Gemini & Nano-Banana images and videos. Everything runs on your device — no uploads, no accounts, no internet.</p>
    <div class="chips">
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg><span data-i18n="chip1">100% private</span></span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg><span data-i18n="chip2">Images & video</span></span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg><span data-i18n="chip3">Offline AI</span></span>
      <span class="chip"><svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></svg><span data-i18n="chip4">Free forever</span></span>
    </div>
  </section>

  <div class="tabs-wrap">
    <div class="tabs" role="tablist">
      <button class="tab" role="tab" id="tab-image" aria-selected="true" data-tab="image">
        <svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2.5"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="m3.5 17 5-4.5 4 3.5 3-2.5 5 4"/></svg>
        <span data-i18n="tabImages">Images</span>
      </button>
      <button class="tab" role="tab" id="tab-video" aria-selected="false" data-tab="video">
        <svg viewBox="0 0 24 24"><rect x="2.5" y="5.5" width="13" height="13" rx="2.5"/><path d="m16 10.5 5.5-3v9l-5.5-3z"/></svg>
        <span data-i18n="tabVideos">Videos</span>
      </button>
      <button class="tab" role="tab" id="tab-history" aria-selected="false" data-tab="history">
        <svg viewBox="0 0 24 24"><path d="M12 8v5l3 2"/><circle cx="12" cy="12" r="9"/></svg>
        <span data-i18n="tabHistory">History</span>
        <span class="badge-count" id="histCount" hidden>0</span>
      </button>
      <button class="tab" role="tab" id="tab-settings" aria-selected="false" data-tab="settings">
        <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.6 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.6a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
        <span data-i18n="tabSettings">Settings</span>
      </button>
    </div>
  </div>

  <section id="panel-image" class="panel" role="tabpanel">
    <iframe id="frameImage" class="engine-frame" src="image.html" title="Image remover"></iframe>
  </section>

  <section id="panel-video" class="panel" role="tabpanel" hidden>
    <iframe id="frameVideo" class="engine-frame" src="video.html" title="Video remover"></iframe>
  </section>

  <section id="panel-history" class="panel" role="tabpanel" hidden>
    <div class="history-toolbar">
      <span class="set-title" style="margin:0" data-i18n="historyTitle">Recent History</span>
      <button class="btn danger sm" id="clearHistory" data-i18n="clearHistory">Clear all</button>
    </div>
    <div id="historyEmpty" class="history-empty" data-i18n="historyEmpty">No cleaned files yet. Your cleaned images & videos will appear here automatically.</div>
    <div id="historyList" class="history-list"></div>
  </section>

  <section id="panel-settings" class="panel" role="tabpanel" hidden>
    <div class="settings-grid">
      <div class="set-card">
        <h3 class="set-title"><svg viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg><span data-i18n="setSave">Save & Output</span></h3>
        <div class="row"><div><label data-i18n="setFolder">Save folder</label><div class="hint" data-i18n="setFolderHint">Smart gallery folders for instant visibility</div></div>
          <select id="setFolder">
            <option value="downloads">Downloads</option>
            <option value="pictures" selected>Pictures / SW StarRemover</option>
            <option value="movies">Movies / SW StarRemover</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setImgFmt">Image format</label></div>
          <select id="setImgFmt">
            <option value="png">PNG (lossless)</option>
            <option value="jpeg">JPG (quality)</option>
            <option value="webp">WebP</option>
            <option value="avif">AVIF</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setImgQ">Image quality</label></div>
          <input type="range" id="setImgQ" min="50" max="100" value="95">
        </div>
        <div class="row"><div><label data-i18n="setVidFmt">Video format</label></div>
          <select id="setVidFmt">
            <option value="mp4">MP4 (H.264)</option>
            <option value="webm">WebM (VP9)</option>
            <option value="gif">GIF (max 15s, 480p)</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setVidRes">Video resolution</label></div>
          <select id="setVidRes">
            <option value="original">Original</option>
            <option value="1080">1080p</option>
            <option value="720">720p</option>
            <option value="50">50% size</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setVidSpeed">Video speed</label><div class="hint" data-i18n="setVidSpeedHint">Fast/Turbo reduce output fps for quicker transcode</div></div>
          <select id="setVidSpeed">
            <option value="normal">Normal (30 fps)</option>
            <option value="fast">Fast (15 fps)</option>
            <option value="turbo">Turbo (10 fps)</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setTrim">Trim video (seconds)</label><div class="hint" data-i18n="setTrimHint">0 = start / 0 = full end</div></div>
          <div style="display:flex;gap:6px">
            <input type="number" id="setTrimStart" min="0" step="0.1" value="0" style="width:72px">
            <input type="number" id="setTrimEnd" min="0" step="0.1" value="0" style="width:72px">
          </div>
        </div>
      </div>

      <div class="set-card">
        <h3 class="set-title"><svg viewBox="0 0 24 24"><path d="M12 2v4M12 18v4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M2 12h4M18 12h4M4.9 19.1l2.8-2.8M16.3 7.7l2.8-2.8"/></svg><span data-i18n="setPreset">Watermark Preset</span></h3>
        <div class="row"><div><label data-i18n="setPresetLabel">AI watermark style</label><div class="hint" data-i18n="setPresetHint">Gemini star is default. Others use offline bar templates.</div></div>
          <select id="setPreset">
            <option value="gemini">Gemini Star (default)</option>
            <option value="chatgpt">ChatGPT / DALL·E</option>
            <option value="midjourney">Midjourney</option>
            <option value="bing">Bing / Copilot</option>
            <option value="meta">Meta AI</option>
            <option value="grok">Grok</option>
            <option value="sora">Sora</option>
            <option value="veo">Veo</option>
            <option value="runway">Runway</option>
            <option value="custom">Custom Mask</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setMask">Custom mask (PNG)</label><div class="hint" data-i18n="setMaskHint">Transparent PNG of the watermark logo</div></div>
          <label class="file-btn"><input type="file" id="maskInput" accept="image/*" hidden><span data-i18n="setMaskBtn">Choose</span></label>
        </div>
        <div class="mask-status" id="maskStatus"></div>
        <div class="row"><div><label data-i18n="setRegion">Video region lock</label><div class="hint" data-i18n="setRegionHint">Auto = detect anywhere; or lock to a corner</div></div>
          <select id="setRegion">
            <option value="auto">Auto detect</option>
            <option value="BR">Bottom-Right</option>
            <option value="BL">Bottom-Left</option>
            <option value="TR">Top-Right</option>
            <option value="TL">Top-Left</option>
          </select>
        </div>
      </div>

      <div class="set-card">
        <h3 class="set-title"><svg viewBox="0 0 24 24"><path d="M12 2L2 7l10 5 10-5-10-5Z"/><path d="M2 17l10 5 10-5M2 12l10 5 10-5"/></svg><span data-i18n="setAI">Offline AI Engine</span></h3>
        <div class="row"><div><label data-i18n="setInpaint">AI Inpainting level</label><div class="hint" data-i18n="setInpaintHint">Exemplar Patch-Match engine for non-Gemini fills</div></div>
          <select id="setInpaint">
            <option value="0">Off (fast diffusion)</option>
            <option value="1">Fast</option>
            <option value="2">Balanced</option>
            <option value="3">Max quality</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setUpscale">AI Upscale</label><div class="hint" data-i18n="setUpscaleHint">Edge-directed resample + unsharp</div></div>
          <select id="setUpscale">
            <option value="1">1x (original)</option>
            <option value="2">2x</option>
            <option value="4">4x</option>
          </select>
        </div>
        <div class="row"><div><label data-i18n="setMeta">Strip metadata (EXIF/GPS)</label><div class="hint" data-i18n="setMetaHint">Always on for re-encoded files</div></div>
          <div class="switch"><input type="checkbox" id="setMeta" checked><i></i></div>
        </div>
        <div class="row"><div><label data-i18n="setAwake">Keep screen on while processing</label></div>
          <div class="switch"><input type="checkbox" id="setAwake" checked><i></i></div>
        </div>
        <div class="row"><div><label data-i18n="setHist">Auto-save to history</label></div>
          <div class="switch"><input type="checkbox" id="setHist" checked><i></i></div>
        </div>
      </div>

      <div class="set-card">
        <h3 class="set-title"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16.5v.01"/></svg><span data-i18n="setAbout">About & Changelog</span></h3>
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px"><span class="version-pill">v2.0 NEBULA</span><span style="color:var(--muted);font-size:.8rem">Ultimate All-in-One</span></div>
        <ul class="about-list">
          <li>Tier 1: Share Sheet, Gallery folders, WakeLock, Video Compare, Multi-Presets, Custom Mask</li>
          <li>Tier 2: Web Worker + OffscreenCanvas, Queue, Region Lock, Speed, Formats, EXIF scrub</li>
          <li>Tier 3: Tamil/English UI, History (IndexedDB), Zoom Loupe, Splash, Shortcuts</li>
          <li>Tier 4: Offline Exemplar AI Inpainting, AI Upscale, Custom Mask Builder</li>
        </ul>
        <p style="margin:10px 0 0;color:var(--muted);font-size:.8rem">Use on your own AI content. SynthID is not touched. Built offline for Termux + GitHub Actions.</p>
      </div>
    </div>
  </section>

  <footer class="foot">
    <p><strong data-i18n="footOut">Output</strong> — <span data-i18n="footOutTxt">Images are saved lossless PNG or chosen format at original resolution; videos use Mediabunny WebCodecs and preserve audio when possible. SynthID is not touched.</span></p>
    <p><strong data-i18n="footEth">Ethics</strong> — <span data-i18n="footEthTxt">Use this on pictures/videos you made yourself. If AI made it, say so when you post.</span></p>
    <p>SW StarRemover · Ultimate All-in-One Offline Studio · Termux + GitHub Actions</p>
  </footer>
</div>

<div id="toast"></div>
<dialog id="viewer">
  <div id="viewerBody"></div>
  <p data-i18n="viewerHint">Press and hold (or right-click) to save.</p>
  <div style="display:flex;justify-content:center;margin-top:8px">
    <button class="btn sm" id="closeView" data-i18n="close">Close</button>
  </div>
</dialog>

<script>
(function(){
  const $=s=>document.querySelector(s);
  const $$=s=>Array.from(document.querySelectorAll(s));
  const root=document.documentElement;
  const frameImage=$('#frameImage');
  const frameVideo=$('#frameVideo');
  const toastEl=$('#toast');

  const I18N={
    en:{
      h1a:"Remove the Gemini", h1b:"star",
      heroSub:"Clean the sparkle mark from your own Gemini & Nano-Banana images and videos. Everything runs on your device — no uploads, no accounts, no internet.",
      chip1:"100% private", chip2:"Images & video", chip3:"Offline AI", chip4:"Free forever",
      tabImages:"Images", tabVideos:"Videos", tabHistory:"History", tabSettings:"Settings",
      historyTitle:"Recent History", clearHistory:"Clear all",
      historyEmpty:"No cleaned files yet. Your cleaned images & videos will appear here automatically.",
      setSave:"Save & Output", setFolder:"Save folder", setFolderHint:"Smart gallery folders for instant visibility",
      setImgFmt:"Image format", setImgQ:"Image quality",
      setVidFmt:"Video format", setVidRes:"Video resolution", setVidSpeed:"Video speed",
      setVidSpeedHint:"Fast/Turbo reduce output fps for quicker transcode",
      setTrim:"Trim video (seconds)", setTrimHint:"0 = start / 0 = full end",
      setPreset:"Watermark Preset", setPresetLabel:"AI watermark style",
      setPresetHint:"Gemini star is default. Others use offline bar templates.",
      setMask:"Custom mask (PNG)", setMaskHint:"Transparent PNG of the watermark logo", setMaskBtn:"Choose",
      setRegion:"Video region lock", setRegionHint:"Auto = detect anywhere; or lock to a corner",
      setAI:"Offline AI Engine", setInpaint:"AI Inpainting level", setInpaintHint:"Exemplar Patch-Match engine for non-Gemini fills",
      setUpscale:"AI Upscale", setUpscaleHint:"Edge-directed resample + unsharp",
      setMeta:"Strip metadata (EXIF/GPS)", setMetaHint:"Always on for re-encoded files",
      setAwake:"Keep screen on while processing", setHist:"Auto-save to history",
      setAbout:"About & Changelog",
      footOut:"Output", footOutTxt:"Images are saved lossless PNG or chosen format at original resolution; videos use Mediabunny WebCodecs and preserve audio when possible. SynthID is not touched.",
      footEth:"Ethics", footEthTxt:"Use this on pictures/videos you made yourself. If AI made it, say so when you post.",
      viewerHint:"Press and hold (or right-click) to save.", close:"Close",
      brandSub:"Gemini watermark cleaner",
      saved:"Saved", historyAdded:"Added to history"
    },
    ta:{
      h1a:"ஜெமினி", h1b:"நட்சத்திரத்தை நீக்கு",
      heroSub:"உங்கள் சொந்த Gemini & Nano-Banana படங்கள்/வீடியோக்களில் உள்ள ஸ்பார்க்கிள் மார்க்கை நீக்குங்கள். அனைத்தும் உங்கள் சாதனத்திலேயே — இணையம் தேவையில்லை.",
      chip1:"100% தனிப்பட்டது", chip2:"படங்கள் & வீடியோ", chip3:"ஆஃப்லைன் AI", chip4:"எப்போதும் இலவசம்",
      tabImages:"படங்கள்", tabVideos:"வீடியோக்கள்", tabHistory:"வரலாறு", tabSettings:"அமைப்புகள்",
      historyTitle:"சமீபத்திய வரலாறு", clearHistory:"அனைத்தையும் அழி",
      historyEmpty:"இன்னும் சுத்திகரிக்கப்பட்ட கோப்புகள் இல்லை. அவை தானாகவே இங்கே தோன்றும்.",
      setSave:"சேமிப்பு & வெளியீடு", setFolder:"சேமிப்பு கோப்புறை", setFolderHint:"கேலரியில் உடனே தெரிய சிறப்பு கோப்புறைகள்",
      setImgFmt:"பட வடிவம்", setImgQ:"பட தரம்",
      setVidFmt:"வீடியோ வடிவம்", setVidRes:"வீடியோ தெளிவு", setVidSpeed:"வீடியோ வேகம்",
      setVidSpeedHint:"வேகமான/டர்போ வெளியீட்டு fps-ஐ குறைத்து வேகமாக மாற்றும்",
      setTrim:"வீடியோவை வெட்டு (வினாடிகள்)", setTrimHint:"0 = தொடக்கம் / 0 = முழு முடிவு",
      setPreset:"வாட்டர்மார்க் முன்னமைப்பு", setPresetLabel:"AI வாட்டர்மார்க் பாணி",
      setPresetHint:"Gemini நட்சத்திரம் இயல்புநிலை. மற்றவை ஆஃப்லைன் பார் டெம்ப்ளேட்கள்.",
      setMask:"தனிப்பயன் மாஸ்க் (PNG)", setMaskHint:"வாட்டர்மார்க் லோகோவின் வெளிப்படையான PNG", setMaskBtn:"தேர்வு",
      setRegion:"வீடியோ பகுதி பூட்டு", setRegionHint:"Auto = எங்கும் தேடும்; அல்லது ஒரு மூலைக்கு பூட்டலாம்",
      setAI:"ஆஃப்லைன் AI எந்திரம்", setInpaint:"AI இன்பெயிண்ட் நிலை", setInpaintHint:"Gemini அல்லாத நிரப்புகளுக்கு Exemplar Patch-Match",
      setUpscale:"AI அப்ஸ்கேல்", setUpscaleHint:"Edge-directed resample + unsharp",
      setMeta:"மெட்டாடேட்டா நீக்கு (EXIF/GPS)", setMetaHint:"மறு-என்கோட் கோப்புகளுக்கு எப்போதும் இயக்கத்தில்",
      setAwake:"செயலாக்கும் போது திரையை இயக்கு", setHist:"வரலாற்றில் தானாக சேமி",
      setAbout:"பற்றி & மாற்றங்கள்",
      footOut:"வெளியீடு", footOutTxt:"படங்கள் PNG அல்லது தேர்ந்த வடிவில் சேமிக்கப்படும்; வீடியோக்கள் Mediabunny WebCodecs மூலம் ஒலியுடன். SynthID தொடப்படாது.",
      footEth:"நெறிமுறை", footEthTxt:"நீங்கள் உருவாக்கிய உள்ளடக்கத்திற்கு மட்டும் பயன்படுத்தவும். AI உருவாக்கியதெனில் சொல்லவும்.",
      viewerHint:"சேமிக்க அழுத்தி பிடிக்கவும் (அல்லது right-click).", close:"மூடு",
      brandSub:"ஜெமினி வாட்டர்மார்க் கிளீனர்",
      saved:"சேமிக்கப்பட்டது", historyAdded:"வரலாற்றில் சேர்க்கப்பட்டது"
    }
  };
  let lang = localStorage.getItem('sw-lang') || 'en';
  function t(k){ return (I18N[lang] && I18N[lang][k]) || I18N.en[k] || k; }
  function applyLang(){
    $$('[data-i18n]').forEach(el=>{ const k=el.dataset.i18n; el.textContent=t(k); });
    $('#brandSub').textContent=t('brandSub');
    $('#langBtn').textContent = lang==='en'?'EN':'தமிழ்';
    document.documentElement.lang = lang;
    [frameImage,frameVideo].forEach(f=>{try{f.contentWindow.postMessage({type:'sw-lang',lang},'*')}catch(e){}});
  }
  $('#langBtn').onclick=()=>{ lang = lang==='en'?'ta':'en'; localStorage.setItem('sw-lang',lang); applyLang(); };

  const settings={
    saveFolder:'downloads',
    imageFormat:'png', imageQuality:0.95,
    videoFormat:'mp4', videoRes:'original', videoSpeed:'normal',
    trimStart:0, trimEnd:0,
    exifScrub:true, keepScreenOn:true, autoHistory:true,
    preset:'gemini', regionLock:'auto',
    aiInpaintLevel:0, aiUpscale:1,
    lang:lang,
    customMask:null
  };
  let runtimeMask = null;

  function loadSettings(){
    try{
      const s=JSON.parse(localStorage.getItem('sw-settings')||'{}');
      Object.assign(settings, s);
    }catch(e){}
    if(!settings.saveFolder) settings.saveFolder='downloads';
    // set UI
    $('#setFolder').value=settings.saveFolder;
    $('#setImgFmt').value=settings.imageFormat;
    $('#setImgQ').value=Math.round((settings.imageQuality||0.95)*100);
    $('#setVidFmt').value=settings.videoFormat;
    $('#setVidRes').value=settings.videoRes;
    $('#setVidSpeed').value=settings.videoSpeed;
    $('#setTrimStart').value=settings.trimStart||0;
    $('#setTrimEnd').value=settings.trimEnd||0;
    $('#setPreset').value=settings.preset;
    $('#setRegion').value=settings.regionLock;
    $('#setInpaint').value=String(settings.aiInpaintLevel||0);
    $('#setUpscale').value=String(settings.aiUpscale||1);
    $('#setMeta').checked=!!settings.exifScrub;
    $('#setAwake').checked=!!settings.keepScreenOn;
    $('#setHist').checked=!!settings.autoHistory;
  }
  function saveSettings(){
    const copy={...settings}; delete copy.customMask;
    localStorage.setItem('sw-settings', JSON.stringify(copy));
  }
  function publicSettings(){
    const s={...settings};
    if(runtimeMask) s.customMask={w:runtimeMask.w,h:runtimeMask.h,data:runtimeMask.data};
    return s;
  }
  function broadcast(){
    [frameImage,frameVideo].forEach(f=>{
      try{ f.contentWindow.postMessage({type:'sw-settings', settings:publicSettings()}, '*'); }catch(e){}
    });
  }
  function bind(id, ev, fn){ const el=$(id); if(el) el.addEventListener(ev, fn); }

  bind('#setFolder','change',e=>{ settings.saveFolder=e.target.value; saveSettings(); broadcast(); });
  bind('#setImgFmt','change',e=>{ settings.imageFormat=e.target.value; saveSettings(); broadcast(); });
  bind('#setImgQ','input',e=>{ settings.imageQuality=Number(e.target.value)/100; saveSettings(); broadcast(); });
  bind('#setVidFmt','change',e=>{ settings.videoFormat=e.target.value; saveSettings(); broadcast(); });
  bind('#setVidRes','change',e=>{ settings.videoRes=e.target.value; saveSettings(); broadcast(); });
  bind('#setVidSpeed','change',e=>{ settings.videoSpeed=e.target.value; saveSettings(); broadcast(); });
  bind('#setTrimStart','input',e=>{ settings.trimStart=Math.max(0,Number(e.target.value)||0); saveSettings(); broadcast(); });
  bind('#setTrimEnd','input',e=>{ settings.trimEnd=Math.max(0,Number(e.target.value)||0); saveSettings(); broadcast(); });
  bind('#setPreset','change',e=>{ settings.preset=e.target.value; saveSettings(); broadcast(); });
  bind('#setRegion','change',e=>{ settings.regionLock=e.target.value; saveSettings(); broadcast(); });
  bind('#setInpaint','change',e=>{ settings.aiInpaintLevel=Number(e.target.value); saveSettings(); broadcast(); });
  bind('#setUpscale','change',e=>{ settings.aiUpscale=Number(e.target.value); saveSettings(); broadcast(); });
  bind('#setMeta','change',e=>{ settings.exifScrub=e.target.checked; saveSettings(); broadcast(); });
  bind('#setAwake','change',e=>{ settings.keepScreenOn=e.target.checked; saveSettings(); if(window.Android && Android.setKeepScreenOn) Android.setKeepScreenOn(false); });
  bind('#setHist','change',e=>{ settings.autoHistory=e.target.checked; saveSettings(); broadcast(); });

  bind('#maskInput','change', async e=>{
    const file=e.target.files && e.target.files[0];
    if(!file) return;
    try{
      const bmp=await createImageBitmap(file);
      const c=document.createElement('canvas'); c.width=bmp.width; c.height=bmp.height;
      const ctx=c.getContext('2d'); ctx.drawImage(bmp,0,0);
      const img=ctx.getImageData(0,0,c.width,c.height);
      const copy=new Uint8ClampedArray(img.data);
      runtimeMask={w:c.width,h:c.height,data:copy};
      $('#maskStatus').textContent='✓ Custom mask loaded ('+c.width+'×'+c.height+')';
      settings.preset='custom';
      $('#setPreset').value='custom';
      saveSettings(); broadcast();
      bmp.close && bmp.close();
    }catch(err){ $('#maskStatus').textContent='Mask load failed'; }
  });

  // Theme
  function setTheme(th){
    root.dataset.theme=th;
    localStorage.setItem('sw-theme',th);
    [frameImage,frameVideo].forEach(f=>{try{f.contentWindow.postMessage({type:'sw-theme',theme:th},'*')}catch(e){}});
  }
  $('#themeBtn').onclick=()=>setTheme(root.dataset.theme==='dark'?'light':'dark');

  // Tabs
  const panels={image:$('#panel-image'),video:$('#panel-video'),history:$('#panel-history'),settings:$('#panel-settings')};
  function setTab(tab){
    $$('.tab').forEach(b=>b.setAttribute('aria-selected', String(b.dataset.tab===tab)));
    Object.keys(panels).forEach(k=>{ panels[k].hidden = k!==tab; });
    const fr = tab==='image'?frameImage:(tab==='video'?frameVideo:null);
    if(fr){ try{ fr.contentWindow.postMessage({type:'sw-measure'},'*'); }catch(e){} }
    if(tab==='history') renderHistory();
    window.scrollTo({top:0,behavior:'smooth'});
  }
  $$('.tab').forEach(b=>b.onclick=()=>setTab(b.dataset.tab));

  // Height
  window.addEventListener('message', ev=>{
    const d=ev.data||{};
    if(d.type==='sw-height' && d.engine){
      const fr = d.engine==='image'?frameImage:frameVideo;
      if(fr && d.height>120) fr.style.height=(d.height+8)+'px';
    }
    if(d.type==='sw-toast'){ showToast(d.text); }
    if(d.type==='sw-history-add'){ addHistory(d).catch(()=>{}); }
    if(d.type==='sw-keep-awake'){
      awakeState[d.engine]=!!d.on;
      const any=Object.values(awakeState).some(Boolean);
      if(window.Android && Android.setKeepScreenOn) Android.setKeepScreenOn(any && settings.keepScreenOn);
    }
  });
  const awakeState={image:false,video:false};

  function showToast(msg){
    toastEl.textContent=msg||'';
    toastEl.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t=setTimeout(()=>toastEl.classList.remove('show'),2400);
  }

  [frameImage,frameVideo].forEach(f=>{
    f.addEventListener('load',()=>{
      setTimeout(()=>{
        try{
          f.contentWindow.postMessage({type:'sw-theme',theme:root.dataset.theme},'*');
          f.contentWindow.postMessage({type:'sw-lang',lang},'*');
          f.contentWindow.postMessage({type:'sw-settings',settings:publicSettings()},'*');
          f.contentWindow.postMessage({type:'sw-measure'},'*');
        }catch(e){}
      }, 300);
    });
  });

  // ================= IndexedDB History =================
  let dbPromise=null;
  function openDB(){
    if(dbPromise) return dbPromise;
    dbPromise=new Promise((resolve,reject)=>{
      const req=indexedDB.open('sw_starremover',1);
      req.onupgradeneeded=()=>{
        const db=req.result;
        if(!db.objectStoreNames.contains('history')){
          db.createObjectStore('history',{keyPath:'id',autoIncrement:true});
        }
      };
      req.onsuccess=()=>resolve(req.result);
      req.onerror=()=>reject(req.error);
    });
    return dbPromise;
  }
  async function dbAdd(rec){
    const db=await openDB();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction('history','readwrite');
      tx.objectStore('history').add(rec);
      tx.oncomplete=()=>resolve(); tx.onerror=()=>reject(tx.error);
    });
  }
  async function dbAll(){
    const db=await openDB();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction('history','readonly');
      const req=tx.objectStore('history').getAll();
      req.onsuccess=()=>resolve(req.result||[]);
      req.onerror=()=>reject(req.error);
    });
  }
  async function dbClear(){
    const db=await openDB();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction('history','readwrite');
      tx.objectStore('history').clear();
      tx.oncomplete=()=>resolve(); tx.onerror=()=>reject(tx.error);
    });
  }
  async function dbDelete(id){
    const db=await openDB();
    return new Promise((resolve,reject)=>{
      const tx=db.transaction('history','readwrite');
      tx.objectStore('history').delete(id);
      tx.oncomplete=()=>resolve(); tx.onerror=()=>reject(tx.error);
    });
  }

  async function addHistory(d){
    if(!settings.autoHistory) return;
    const rec={
      kind:d.kind||'image', name:d.name||'cleaned', blob:d.blob,
      thumb:d.thumb||'', size:d.size|| (d.blob?d.blob.size:0),
      date:Date.now()
    };
    await dbAdd(rec);
    await refreshHistoryCount();
  }
  async function refreshHistoryCount(){
    try{
      const all=await dbAll();
      const cnt=all.length;
      const el=$('#histCount');
      if(cnt>0){ el.hidden=false; el.textContent = cnt>99?'99+':String(cnt); }
      else el.hidden=true;
    }catch(e){}
  }

  async function saveBlobChunked(blob, filename, folder){
    if(window.Android && window.Android.startFile){
      const CHUNK=256*1024;
      const buf=await blob.arrayBuffer();
      const bytes=new Uint8Array(buf);
      window.Android.startFile(filename, blob.type||'application/octet-stream', bytes.length, folder||'downloads');
      for(let i=0;i<bytes.length;i+=CHUNK){
        const slice=bytes.subarray(i,Math.min(i+CHUNK,bytes.length));
        let bin='';
        for(let j=0;j<slice.length;j++) bin+=String.fromCharCode(slice[j]);
        window.Android.appendChunk(btoa(bin));
        if(i%(1024*1024)<CHUNK) await new Promise(r=>setTimeout(r,0));
      }
      window.Android.finishFile();
      return true;
    }
    const a=document.createElement('a'); const url=URL.createObjectURL(blob);
    a.href=url; a.download=filename; document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(()=>URL.revokeObjectURL(url),5000);
    return true;
  }

  function fmtSize(n){
    if(!n) return '0 B';
    if(n<1024) return n+' B';
    if(n<1048576) return (n/1024).toFixed(1)+' KB';
    return (n/1048576).toFixed(1)+' MB';
  }
  function fmtDate(ts){
    try{ return new Date(ts).toLocaleString(); }catch(e){ return ''; }
  }

  let historyItems=[];
  async function renderHistory(){
    const listEl=$('#historyList'), emptyEl=$('#historyEmpty');
    try{ historyItems=await dbAll(); }catch(e){ historyItems=[]; }
    historyItems.sort((a,b)=>b.date-a.date);
    if(!historyItems.length){
      emptyEl.hidden=false; listEl.innerHTML=''; return;
    }
    emptyEl.hidden=true;
    listEl.innerHTML='';
    for(const it of historyItems){
      const div=document.createElement('div');
      div.className='h-item';
      const thumbHTML = it.thumb
        ? '<img src="'+it.thumb+'" alt="">'
        : '<span class="kind">'+it.kind.toUpperCase()+'</span>';
      div.innerHTML =
        '<div class="h-thumb">'+thumbHTML+'</div>'+
        '<div class="h-meta">'+
          '<div class="h-name"></div>'+
          '<div class="h-sub">'+it.kind.toUpperCase()+' · '+fmtSize(it.size)+' · '+fmtDate(it.date)+'</div>'+
        '</div>'+
        '<div class="h-actions">'+
          '<button class="btn sm primary" data-act="save">Save</button>'+
          '<button class="btn sm" data-act="view">View</button>'+
          '<button class="btn sm danger" data-act="del">Delete</button>'+
        '</div>';
      div.querySelector('.h-name').textContent=it.name;
      div.querySelector('[data-act="save"]').onclick=async()=>{
        const folder = it.kind==='video'?'movies':'pictures';
        await saveBlobChunked(it.blob, it.name, folder);
        showToast(t('saved'));
      };
      div.querySelector('[data-act="view"]').onclick=()=>{
        const body=$('#viewerBody');
        const url=URL.createObjectURL(it.blob);
        if(it.kind==='video'){
          body.innerHTML='<video class="d-media" controls playsinline src="'+url+'"></video>';
        } else {
          body.innerHTML='<img class="d-media" src="'+url+'" alt="">';
        }
        $('#viewer').showModal();
        $('#viewer').addEventListener('close',()=>{ try{URL.revokeObjectURL(url);}catch(e){} }, {once:true});
      };
      div.querySelector('[data-act="del"]').onclick=async()=>{
        await dbDelete(it.id); await renderHistory(); await refreshHistoryCount();
      };
      listEl.appendChild(div);
    }
  }
  $('#clearHistory').onclick=async()=>{
    await dbClear(); historyItems=[]; await renderHistory(); await refreshHistoryCount();
  };

  // Shared files from Android
  async function checkShared(){
    if(!window.Android || !Android.getSharedFiles) return;
    let list=[];
    try{ list=JSON.parse(Android.getSharedFiles()); }catch(e){}
    if(!list.length) return;
    const files=[];
    for(const it of list){
      try{
        const r=await fetch(it.url);
        const b=await r.blob();
        files.push({name:it.name,type:it.mime||b.type,url:URL.createObjectURL(b)});
      }catch(e){}
    }
    try{ if(Android.clearShared) Android.clearShared(); }catch(e){}
    if(!files.length) return;
    const hasVideo=files.some(f=>(f.type||'').startsWith('video/'));
    const target=hasVideo?'video':'image';
    setTab(target);
    const fr = target==='video'?frameVideo:frameImage;
    setTimeout(()=>{ try{ fr.contentWindow.postMessage({type:'sw-open-files', files}, '*'); }catch(e){} }, 500);
    showToast(files.length+' file(s) received');
  }
  window.swOnShared=checkShared;

  // Launch action from shortcut
  function checkLaunch(){
    if(!window.Android || !Android.getLaunchAction) return;
    try{
      const a=Android.getLaunchAction();
      if(a==='video') setTab('video');
      else if(a==='image') setTab('image');
    }catch(e){}
  }

  // Startup
  loadSettings();
  applyLang();
  const savedTheme=localStorage.getItem('sw-theme');
  if(savedTheme==='light'||savedTheme==='dark') root.dataset.theme=savedTheme;
  broadcast();
  refreshHistoryCount();
  setTimeout(()=>{ $('#splash').classList.add('hide'); }, 1150);
  setTimeout(()=>{ checkLaunch(); checkShared(); }, 700);

  // viewer close
  $('#closeView').onclick=()=>$('#viewer').close();
  $('#viewer').addEventListener('click', e=>{ if(e.target===$('#viewer')) $('#viewer').close(); });

  // welcome toast
  setTimeout(()=>showToast('SW StarRemover v2.0 NEBULA ready'), 1500);
})();
</script>
</body>
</html>
'''
open(os.path.join(ASSETS, "index.html"), "w", encoding="utf-8").write(SHELL)
print("✓ Shell index.html written:", len(SHELL), "bytes")

# ============================================================
# Workflow update (multi-density icons)
# ============================================================
wf = r'''name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Set up Android SDK
        uses: android-actions/setup-android@v4.0.4

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4

      - name: Generate keystore
        run: |
          keytool -genkey -v -keystore keystore.jks -alias key \
            -keyalg RSA -keysize 2048 -validity 10000 \
            -storepass android -keypass android \
            -dname "CN=SWStarRemover, OU=App, O=SWStarRemover, L=Chennai, S=TN, C=IN"

      - name: Install ImageMagick
        run: |
          sudo apt-get update
          sudo apt-get install -y imagemagick

      - name: Generate launcher icons
        run: |
          convert -size 192x192 gradient:"#7c5cff"-"#37b8ff" \
            -fill white \
            -draw "polygon 96,22 110,82 170,96 110,110 96,170 82,110 22,96 82,82" \
            /tmp/icon.png
          for pair in mdpi:48 hdpi:72 xhdpi:96 xxhdpi:144 xxxhdpi:192; do
            name=${pair%%:*}
            size=${pair##*:}
            mkdir -p app/src/main/res/mipmap-$name
            convert /tmp/icon.png -resize ${size}x${size} app/src/main/res/mipmap-$name/ic_launcher.png
          done

      - name: Build release APK
        run: gradle assembleRelease --no-daemon

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: SW-StarRemover-APK
          path: app/build/outputs/apk/release/*.apk

      - name: Create Release (on tag)
        if: startsWith(github.ref, 'refs/tags/')
        uses: softprops/action-gh-release@v2
        with:
          files: app/build/outputs/apk/release/*.apk
          generate_release_notes: true
'''
open(".github/workflows/build.yml","w",encoding="utf-8").write(wf)
print("✓ Workflow updated with multi-density icons")

print("\n=== DONE ===")
print("Next: git add . && git commit -m 'SW StarRemover v2.0 NEBULA Ultimate All-in-One' && git push -u origin main")
