package com.staremover.app;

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
