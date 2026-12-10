package tangai.v1.bridge;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.os.Handler;
import tangai.v1.TxtPickerActivity;
import android.os.Looper;
import android.webkit.JavascriptInterface;
import org.json.JSONArray;
import org.json.JSONObject;
import tangai.v1.data.PhraseRepository;
import tangai.v1.logic.PasteHelper;
import tangai.v1.service.FloatingOverlayService;

public class PanelBridge {
    private final FloatingOverlayService service;
    private final Handler sequenceHandler;

    public PanelBridge(FloatingOverlayService service) {
        this.service = service;
        this.sequenceHandler = new Handler(Looper.getMainLooper());
    }

    @JavascriptInterface
    public String getTabsJson() {
        return PhraseRepository.getTabsJson(service);
    }

    @JavascriptInterface
    public String getPhrasesJson(String tabId) {
        return PhraseRepository.getPhrasesAsJson(service, tabId);
    }

    @JavascriptInterface
    public String getSetupsJson() {
        return PhraseRepository.getSetupsJson(service);
    }

    @JavascriptInterface
    public void saveSetup(String name, String stepsJsonArray) {
        PhraseRepository.saveSetup(service, name, stepsJsonArray);
    }

    @JavascriptInterface
    public void updateSetup(int setupIndex, String name, String stepsJsonArray) {
        PhraseRepository.updateSetup(service, setupIndex, name, stepsJsonArray);
    }

    @JavascriptInterface
    public void moveSetup(int fromIndex, int toIndex) {
        PhraseRepository.moveSetup(service, fromIndex, toIndex);
    }

    @JavascriptInterface
    public void deleteSetup(int index) {
        PhraseRepository.deleteSetup(service, index);
    }

    @JavascriptInterface
    public void deleteSetupsBatch(String indicesJsonArray) {
        PhraseRepository.deleteSetupsBatch(service, indicesJsonArray);
    }

    @JavascriptInterface
    public void pasteText(final String text, final boolean autoSend) {
        service.runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                PasteHelper.copyAndAutoPaste(service, text, autoSend);
            }
        });
    }

    @JavascriptInterface
    public void sendSequence(final String stepsJsonArrayStr, final boolean hideWhileRunning) {
        sequenceHandler.removeCallbacksAndMessages(null);
        try {
            final JSONArray arr = new JSONArray(stepsJsonArrayStr);
            final int total = arr.length();
            if (total == 0) {
                return;
            }

            if (hideWhileRunning) {
                service.runOnServiceUiThread(new Runnable() {
                    @Override
                    public void run() {
                        service.setGhostMode(true);
                    }
                });
            }

            long cumulativeTriggerTime = 0L;

            for (int i = 0; i < total; i++) {
                final int stepIndex = i;
                JSONObject stepObj = arr.getJSONObject(i);
                final String msg = stepObj.getString("text");
                int ownDelayMs = (i == 0) ? 0 : Math.max(100, stepObj.optInt("delayMs", 2000));

                cumulativeTriggerTime += ownDelayMs;

                final boolean isLast = (i == total - 1);
                final int nextWaitMs;
                if (isLast) {
                    nextWaitMs = 0;
                } else {
                    JSONObject nextObj = arr.getJSONObject(i + 1);
                    nextWaitMs = Math.max(100, nextObj.optInt("delayMs", 2000));
                }

                sequenceHandler.postDelayed(new Runnable() {
                    @Override
                    public void run() {
                        PasteHelper.copyAndAutoPaste(service, msg, true);
                        if (isLast) {
                            service.notifySequenceStep(stepIndex + 1, total, 0);
                            sequenceHandler.postDelayed(new Runnable() {
                                @Override
                                public void run() {
                                    service.setGhostMode(false);
                                    service.notifySequenceFinished();
                                }
                            }, 450);
                        } else {
                            service.notifySequenceStep(stepIndex + 1, total, nextWaitMs);
                        }
                    }
                }, cumulativeTriggerTime);
            }
        } catch (Exception e) {
            service.setGhostMode(false);
            e.printStackTrace();
        }
    }

    @JavascriptInterface
    public void cancelSequence() {
        sequenceHandler.removeCallbacksAndMessages(null);
        service.runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                service.setGhostMode(false);
            }
        });
    }

    @JavascriptInterface
    public void movePanelBy(final int dx, final int dy) {
        service.runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                service.movePanelBy(dx, dy);
            }
        });
    }

    @JavascriptInterface
    public void setPanelFocusable(final boolean focusable) {
        service.runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                service.setPanelFocusable(focusable);
            }
        });
    }

    @JavascriptInterface
    public void collapseToFab() {
        service.runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                service.setGhostMode(false);
                service.setPanelFocusable(false);
                service.showFabAndHidePanel();
            }
        });
    }

    @JavascriptInterface
    public void openTxtFilePicker() {
        try {
            Intent intent = new Intent(service, TxtPickerActivity.class);
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            service.startActivity(intent);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    @JavascriptInterface
    public String getLoadedTxtJson() {
        return PhraseRepository.getLoadedTxtJson(service);
    }

    @JavascriptInterface
    public void clearLoadedTxt() {
        PhraseRepository.clearLoadedTxt(service);
    }

    @JavascriptInterface
    public String getClipboardText() {
        try {
            ClipboardManager cm = (ClipboardManager) service.getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null && cm.hasPrimaryClip()) {
                ClipData clip = cm.getPrimaryClip();
                if (clip != null && clip.getItemCount() > 0) {
                    CharSequence cs = clip.getItemAt(0).coerceToText(service);
                    if (cs != null) {
                        return cs.toString();
                    }
                }
            }
        } catch (Exception ignored) {}
        return "";
    }

    @JavascriptInterface
    public void copyPlainText(String text) {
        if (text == null || text.length() == 0) return;
        try {
            ClipboardManager cm = (ClipboardManager) service.getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) {
                cm.setPrimaryClip(ClipData.newPlainText("QuickPasteTxt", text));
            }
        } catch (Exception ignored) {}
    }
}