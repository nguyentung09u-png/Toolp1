package tangai.v1.service;

import android.app.Service;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Outline;
import android.graphics.PixelFormat;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewOutlineProvider;
import android.view.WindowManager;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;
import tangai.v1.bridge.PanelBridge;

public class FloatingOverlayService extends Service {
    public static final String ACTION_SYNC_PANEL = "tangai.v1.ACTION_SYNC_PANEL";

    private WindowManager windowManager;
    private Handler mainHandler;

    private TextView fabView;
    private WindowManager.LayoutParams fabParams;

    private FrameLayout panelContainer;
    private WebView panelWebView;
    private WindowManager.LayoutParams panelParams;

    @Override
    public void onCreate() {
        super.onCreate();
        mainHandler = new Handler(Looper.getMainLooper());
        windowManager = (WindowManager) getSystemService(WINDOW_SERVICE);
        initFloatingFab();
        initFloatingPanel();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && ACTION_SYNC_PANEL.equals(intent.getAction())) {
            syncPanelDataNow();
            return START_STICKY;
        }
        if (panelWebView != null) {
            panelWebView.reload();
        }
        return START_STICKY;
    }

    public void syncPanelDataNow() {
        runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                if (panelWebView != null) {
                    panelWebView.loadUrl("javascript:if(typeof onExternalRestore==='function'){onExternalRestore();}else if(typeof refreshPhrases==='function'){refreshPhrases();}");
                }
            }
        });
    }

    private int dp(int value) {
        return (int) TypedValue.applyDimension(
            TypedValue.COMPLEX_UNIT_DIP,
            value,
            getResources().getDisplayMetrics()
        );
    }

    private int getOverlayWindowType() {
        if (Build.VERSION.SDK_INT >= 26) {
            return WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY;
        }
        return WindowManager.LayoutParams.TYPE_PHONE;
    }

    private void initFloatingFab() {
        int fabSize = dp(54);

        fabView = new TextView(this);
        fabView.setText("📋");
        fabView.setTextSize(TypedValue.COMPLEX_UNIT_SP, 22);
        fabView.setTextColor(Color.WHITE);
        fabView.setGravity(Gravity.CENTER);

        GradientDrawable circleBg = new GradientDrawable();
        circleBg.setShape(GradientDrawable.OVAL);
        circleBg.setColor(Color.parseColor("#0EA5E9"));
        circleBg.setStroke(dp(2), Color.parseColor("#38BDF8"));
        fabView.setBackground(circleBg);

        if (Build.VERSION.SDK_INT >= 21) {
            fabView.setElevation(dp(6));
        }

        fabParams = new WindowManager.LayoutParams(
            fabSize,
            fabSize,
            getOverlayWindowType(),
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
            PixelFormat.TRANSLUCENT
        );
        fabParams.gravity = Gravity.TOP | Gravity.START;
        fabParams.x = dp(16);
        fabParams.y = dp(180);

        fabView.setOnTouchListener(new View.OnTouchListener() {
            private int initialX;
            private int initialY;
            private float initialTouchX;
            private float initialTouchY;
            private boolean isMoved;

            @Override
            public boolean onTouch(View v, MotionEvent event) {
                switch (event.getAction()) {
                    case MotionEvent.ACTION_DOWN:
                        initialX = fabParams.x;
                        initialY = fabParams.y;
                        initialTouchX = event.getRawX();
                        initialTouchY = event.getRawY();
                        isMoved = false;
                        return true;

                    case MotionEvent.ACTION_MOVE:
                        int dx = (int) (event.getRawX() - initialTouchX);
                        int dy = (int) (event.getRawY() - initialTouchY);
                        if (Math.abs(dx) > 10 || Math.abs(dy) > 10) {
                            isMoved = true;
                        }
                        fabParams.x = initialX + dx;
                        fabParams.y = initialY + dy;
                        windowManager.updateViewLayout(fabView, fabParams);
                        return true;

                    case MotionEvent.ACTION_UP:
                        if (!isMoved) {
                            hideFabAndShowPanel();
                        }
                        return true;
                }
                return false;
            }
        });

        windowManager.addView(fabView, fabParams);
    }

    private void initFloatingPanel() {
        final int cornerRadius = dp(18);

        panelContainer = new FrameLayout(this) {
            @Override
            public boolean onTouchEvent(MotionEvent event) {
                if (event.getAction() == MotionEvent.ACTION_OUTSIDE) {
                    setPanelFocusable(false);
                    if (panelWebView != null) {
                        panelWebView.clearFocus();
                    }
                    return true;
                }
                return super.onTouchEvent(event);
            }
        };

        GradientDrawable cardBg = new GradientDrawable();
        cardBg.setShape(GradientDrawable.RECTANGLE);
        cardBg.setCornerRadius(cornerRadius);
        cardBg.setColor(Color.parseColor("#0F172A"));
        cardBg.setStroke(dp(1), Color.parseColor("#334155"));
        panelContainer.setBackground(cardBg);

        if (Build.VERSION.SDK_INT >= 21) {
            panelContainer.setElevation(dp(10));
            panelContainer.setOutlineProvider(new ViewOutlineProvider() {
                @Override
                public void getOutline(View view, Outline outline) {
                    outline.setRoundRect(0, 0, view.getWidth(), view.getHeight(), cornerRadius);
                }
            });
            panelContainer.setClipToOutline(true);
        }

        panelWebView = new WebView(this);
        panelWebView.setBackgroundColor(Color.TRANSPARENT);
        panelWebView.setFocusable(true);
        panelWebView.setFocusableInTouchMode(true);

        WebSettings settings = panelWebView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);

        panelWebView.addJavascriptInterface(new PanelBridge(this), "AndroidPanel");
        panelWebView.setWebViewClient(new WebViewClient());
        panelWebView.loadUrl("file:///android_asset/panel.html");

        FrameLayout.LayoutParams webParams = new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT,
            FrameLayout.LayoutParams.MATCH_PARENT
        );
        panelContainer.addView(panelWebView, webParams);
        panelContainer.setVisibility(View.GONE);

        panelParams = new WindowManager.LayoutParams(
            dp(304),
            dp(460),
            getOverlayWindowType(),
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE
                | WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL
                | WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH,
            PixelFormat.TRANSLUCENT
        );
        panelParams.gravity = Gravity.TOP | Gravity.START;
        panelParams.x = dp(10);
        panelParams.y = dp(75);

        windowManager.addView(panelContainer, panelParams);
    }

    public void movePanelBy(int dx, int dy) {
        if (windowManager == null || panelContainer == null || panelParams == null) {
            return;
        }
        panelParams.x += dx;
        panelParams.y += dy;
        try {
            windowManager.updateViewLayout(panelContainer, panelParams);
        } catch (Exception ignored) {}
    }

    public void setGhostMode(boolean ghost) {
        if (windowManager == null || panelContainer == null || panelParams == null) {
            return;
        }
        if (ghost) {
            panelContainer.setAlpha(0f);
            panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
            panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE;
            panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL;
        } else {
            panelContainer.setAlpha(1f);
            panelParams.flags &= ~WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;
            panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL;
            panelParams.flags |= WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH;
        }
        try {
            windowManager.updateViewLayout(panelContainer, panelParams);
        } catch (Exception ignored) {}
    }

    private boolean isCurrentlyFocusable = false;

    public void setPanelFocusable(boolean focusable) {
        if (windowManager == null || panelContainer == null || panelParams == null) {
            return;
        }
        if (isCurrentlyFocusable == focusable) {
            return;
        }
        isCurrentlyFocusable = focusable;
        panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL;
        panelParams.flags |= WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH;

        if (focusable) {
            panelParams.flags &= ~WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE;
            panelParams.softInputMode = WindowManager.LayoutParams.SOFT_INPUT_ADJUST_PAN;
        } else {
            panelParams.flags |= WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE;
        }
        try {
            windowManager.updateViewLayout(panelContainer, panelParams);
            if (focusable && panelWebView != null) {
                panelWebView.requestFocus();
            }
        } catch (Exception ignored) {}
    }

    public void hideFabAndShowPanel() {
        if (fabView != null && panelContainer != null) {
            setGhostMode(false);
            setPanelFocusable(false);
            fabView.setVisibility(View.GONE);
            panelParams.x = fabParams.x;
            panelParams.y = fabParams.y;
            windowManager.updateViewLayout(panelContainer, panelParams);
            if (panelWebView != null) {
                panelWebView.loadUrl("javascript:refreshPhrases()");
            }
            panelContainer.setVisibility(View.VISIBLE);
        }
    }

    public void showFabAndHidePanel() {
        if (fabView != null && panelContainer != null) {
            setGhostMode(false);
            setPanelFocusable(false);
            panelContainer.setVisibility(View.GONE);
            fabView.setVisibility(View.VISIBLE);
        }
    }

    public void notifySequenceStep(final int sentCount, final int totalCount, final int nextDelayMs) {
        runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                if (panelWebView != null) {
                    panelWebView.loadUrl("javascript:onSequenceStep(" + sentCount + "," + totalCount + "," + nextDelayMs + ")");
                }
            }
        });
    }

    public void notifySequenceFinished() {
        runOnServiceUiThread(new Runnable() {
            @Override
            public void run() {
                if (panelWebView != null) {
                    panelWebView.loadUrl("javascript:onSequenceDone()");
                }
            }
        });
    }

    public void runOnServiceUiThread(Runnable runnable) {
        if (mainHandler != null) {
            mainHandler.post(runnable);
        }
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        if (windowManager != null) {
            if (fabView != null) {
                windowManager.removeView(fabView);
            }
            if (panelContainer != null) {
                windowManager.removeView(panelContainer);
            }
        }
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
