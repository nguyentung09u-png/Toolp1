package tangai.v1.bridge;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import android.widget.Toast;
import tangai.v1.data.PhraseRepository;
import tangai.v1.service.AutoPasteAccessibilityService;
import tangai.v1.service.FloatingOverlayService;

public class MainBridge {
    private final Activity activity;

    public MainBridge(Activity activity) {
        this.activity = activity;
    }

    private void notifyFloatingPanelSync() {
        try {
            Intent intent = new Intent(activity, FloatingOverlayService.class);
            intent.setAction(FloatingOverlayService.ACTION_SYNC_PANEL);
            activity.startService(intent);
        } catch (Exception ignored) {}
    }

    @JavascriptInterface
    public boolean hasOverlayPermission() {
        if (Build.VERSION.SDK_INT >= 23) {
            return Settings.canDrawOverlays(activity);
        }
        return true;
    }

    @JavascriptInterface
    public boolean hasAccessibilityPermission() {
        return AutoPasteAccessibilityService.isServiceEnabled();
    }

    @JavascriptInterface
    public void requestOverlayPermission() {
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                if (Build.VERSION.SDK_INT >= 23) {
                    Intent intent = new Intent(
                        Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse("package:" + activity.getPackageName())
                    );
                    activity.startActivity(intent);
                }
            }
        });
    }

    @JavascriptInterface
    public void requestAccessibilityPermission() {
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                Intent intent = new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS);
                activity.startActivity(intent);
                Toast.makeText(activity, "Bật mục 'QuickPaste Floating' để tự động dán", Toast.LENGTH_LONG).show();
            }
        });
    }

    @JavascriptInterface
    public void startFloatingService() {
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                if (!hasOverlayPermission()) {
                    Toast.makeText(activity, "Vui lòng cấp quyền hiển thị trên ứng dụng khác trước", Toast.LENGTH_SHORT).show();
                    requestOverlayPermission();
                    return;
                }
                Intent intent = new Intent(activity, FloatingOverlayService.class);
                activity.startService(intent);
                Toast.makeText(activity, "Đã bật nút nổi FAB", Toast.LENGTH_SHORT).show();
            }
        });
    }

    @JavascriptInterface
    public void stopFloatingService() {
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                Intent intent = new Intent(activity, FloatingOverlayService.class);
                activity.stopService(intent);
                Toast.makeText(activity, "Đã tắt nút nổi FAB", Toast.LENGTH_SHORT).show();
            }
        });
    }

    @JavascriptInterface
    public String getTabsJson() {
        return PhraseRepository.getTabsJson(activity);
    }

    @JavascriptInterface
    public String createTab(String name) {
        String id = PhraseRepository.createTab(activity, name);
        notifyFloatingPanelSync();
        return id;
    }

    @JavascriptInterface
    public void renameTab(String tabId, String newName) {
        PhraseRepository.renameTab(activity, tabId, newName);
        notifyFloatingPanelSync();
    }

    @JavascriptInterface
    public void deleteTab(String tabId) {
        PhraseRepository.deleteTab(activity, tabId);
        notifyFloatingPanelSync();
    }

    @JavascriptInterface
    public String getPhrasesJson(String tabId) {
        return PhraseRepository.getPhrasesAsJson(activity, tabId);
    }

    @JavascriptInterface
    public void addPhrase(String tabId, String text) {
        PhraseRepository.addPhrase(activity, tabId, text);
        notifyFloatingPanelSync();
    }

    @JavascriptInterface
    public void deletePhrase(String tabId, int index) {
        PhraseRepository.removePhrase(activity, tabId, index);
        notifyFloatingPanelSync();
    }

    @JavascriptInterface
    public String exportJsonFile() {
        String savedPath = PhraseRepository.exportJsonFileToDownloads(activity);
        String json = PhraseRepository.exportAllAsPrettyJson(activity);
        try {
            ClipboardManager cm = (ClipboardManager) activity.getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) {
                cm.setPrimaryClip(ClipData.newPlainText("QuickPasteBackup", json));
            }
        } catch (Exception ignored) {}
        return savedPath;
    }

    @JavascriptInterface
    public String exportAllAndCopy() {
        String json = PhraseRepository.exportAllAsPrettyJson(activity);
        try {
            ClipboardManager cm = (ClipboardManager) activity.getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) {
                cm.setPrimaryClip(ClipData.newPlainText("QuickPasteBackup", json));
            }
        } catch (Exception ignored) {}
        return json;
    }

    @JavascriptInterface
    public String getClipboardText() {
        try {
            ClipboardManager cm = (ClipboardManager) activity.getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null && cm.hasPrimaryClip()) {
                ClipData clip = cm.getPrimaryClip();
                if (clip != null && clip.getItemCount() > 0) {
                    CharSequence cs = clip.getItemAt(0).coerceToText(activity);
                    if (cs != null) {
                        return cs.toString();
                    }
                }
            }
        } catch (Exception ignored) {}
        return "";
    }

    @JavascriptInterface
    public String getDownloadBackupJson() {
        return PhraseRepository.readBackupFromDownloads();
    }

    @JavascriptInterface
    public boolean importAllFromJson(String rawJson) {
        boolean ok = PhraseRepository.importAllFromJson(activity, rawJson);
        if (ok) {
            notifyFloatingPanelSync();
        }
        return ok;
    }
}
