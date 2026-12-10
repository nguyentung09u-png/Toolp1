package tangai.v1.service;

import android.accessibilityservice.AccessibilityService;
import android.graphics.Rect;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.DisplayMetrics;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public class AutoPasteAccessibilityService extends AccessibilityService {
    private static AutoPasteAccessibilityService instance;
    private static AccessibilityNodeInfo lastFocusedNode;

    @Override
    protected void onServiceConnected() {
        super.onServiceConnected();
        instance = this;
    }

    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        if (event == null) {
            return;
        }
        int type = event.getEventType();
        if (type == AccessibilityEvent.TYPE_VIEW_FOCUSED
                || type == AccessibilityEvent.TYPE_VIEW_CLICKED
                || type == AccessibilityEvent.TYPE_VIEW_TEXT_SELECTION_CHANGED) {
            AccessibilityNodeInfo source = event.getSource();
            if (source != null && source.isEditable()) {
                // Bỏ qua nếu ô nhập nằm trong cửa sổ Pop-up thu nhỏ
                if (isNodeInsidePopupWindow(source)) {
                    try {
                        source.recycle();
                    } catch (Exception ignored) {}
                    return;
                }
                if (lastFocusedNode != null) {
                    try {
                        lastFocusedNode.recycle();
                    } catch (Exception ignored) {}
                }
                lastFocusedNode = AccessibilityNodeInfo.obtain(source);
            }
        }
    }

    @Override
    public void onInterrupt() {
    }

    @Override
    public void onDestroy() {
        super.onDestroy();
        instance = null;
        lastFocusedNode = null;
    }

    public static boolean isServiceEnabled() {
        return instance != null;
    }

    private static boolean isNodeInsidePopupWindow(AccessibilityNodeInfo node) {
        if (instance == null || node == null || Build.VERSION.SDK_INT < 21) {
            return false;
        }
        try {
            AccessibilityWindowInfo win = node.getWindow();
            if (win == null) {
                return false;
            }
            DisplayMetrics dm = instance.getResources().getDisplayMetrics();
            Rect bounds = new Rect();
            win.getBoundsInScreen(bounds);
            boolean isPopup = (bounds.width() < dm.widthPixels * 0.88f)
                    || (bounds.height() < dm.heightPixels * 0.72f);
            win.recycle();
            return isPopup;
        } catch (Exception ignored) {
            return false;
        }
    }

    /**
     * Chỉ lấy Root của ứng dụng chính đang chạy toàn màn hình, bỏ qua các cửa sổ Pop-up nổi.
     */
    private static AccessibilityNodeInfo getMainFullscreenAppRoot() {
        if (instance == null) {
            return null;
        }
        String ownPkg = instance.getPackageName();
        DisplayMetrics dm = instance.getResources().getDisplayMetrics();
        int minFullWidth = (int) (dm.widthPixels * 0.88f);
        int minFullHeight = (int) (dm.heightPixels * 0.72f);

        if (Build.VERSION.SDK_INT >= 21) {
            List<AccessibilityWindowInfo> windows = instance.getWindows();
            if (windows != null) {
                AccessibilityNodeInfo bestFullRoot = null;
                long maxArea = -1L;
                Rect rect = new Rect();

                for (int i = 0; i < windows.size(); i++) {
                    AccessibilityWindowInfo win = windows.get(i);
                    if (win.getType() != AccessibilityWindowInfo.TYPE_APPLICATION) {
                        continue;
                    }
                    win.getBoundsInScreen(rect);
                    // Kệ cửa sổ Pop-up thu nhỏ (chiều rộng hoặc chiều cao nhỏ hơn ngưỡng toàn màn hình)
                    if (rect.width() < minFullWidth || rect.height() < minFullHeight) {
                        continue;
                    }

                    AccessibilityNodeInfo root = win.getRoot();
                    if (root == null) {
                        continue;
                    }
                    CharSequence pkg = root.getPackageName();
                    if (pkg != null && ownPkg.equals(pkg.toString())) {
                        try {
                            root.recycle();
                        } catch (Exception ignored) {}
                        continue;
                    }

                    long area = (long) rect.width() * (long) rect.height();
                    if (area > maxArea) {
                        if (bestFullRoot != null) {
                            try {
                                bestFullRoot.recycle();
                            } catch (Exception ignored) {}
                        }
                        bestFullRoot = root;
                        maxArea = area;
                    } else {
                        try {
                            root.recycle();
                        } catch (Exception ignored) {}
                    }
                }

                if (bestFullRoot != null) {
                    return bestFullRoot;
                }
            }
        }

        AccessibilityNodeInfo activeRoot = instance.getRootInActiveWindow();
        if (activeRoot != null) {
            CharSequence pkg = activeRoot.getPackageName();
            if (pkg != null && ownPkg.equals(pkg.toString())) {
                return null;
            }
            if (!isNodeInsidePopupWindow(activeRoot)) {
                return activeRoot;
            }
        }
        return null;
    }

    public static boolean pasteTextToFocusedInput(final String text, final boolean autoSend) {
        if (instance == null) {
            return false;
        }

        AccessibilityNodeInfo mainRoot = getMainFullscreenAppRoot();
        if (mainRoot == null) {
            return false;
        }

        AccessibilityNodeInfo targetNode = findFocusedInRoot(mainRoot);
        boolean needsClickToActivate = false;

        if (targetNode == null) {
            targetNode = scanBottomInputInRoot(mainRoot);
            if (targetNode != null) {
                needsClickToActivate = true;
            }
        }

        try {
            mainRoot.recycle();
        } catch (Exception ignored) {}

        if (targetNode == null) {
            return false;
        }

        final AccessibilityNodeInfo nodeToUse = targetNode;

        if (needsClickToActivate) {
            nodeToUse.performAction(AccessibilityNodeInfo.ACTION_CLICK);
            nodeToUse.performAction(AccessibilityNodeInfo.ACTION_FOCUS);

            new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                @Override
                public void run() {
                    executePasteAndSend(nodeToUse, text, autoSend);
                    try {
                        nodeToUse.recycle();
                    } catch (Exception ignored) {}
                }
            }, 160);
            return true;
        } else {
            boolean result = executePasteAndSend(nodeToUse, text, autoSend);
            try {
                nodeToUse.recycle();
            } catch (Exception ignored) {}
            return result;
        }
    }

    private static boolean executePasteAndSend(AccessibilityNodeInfo targetNode, String text, boolean autoSend) {
        if (targetNode == null) {
            return false;
        }
        targetNode.refresh();

        boolean success = targetNode.performAction(AccessibilityNodeInfo.ACTION_PASTE);

        if (!success && Build.VERSION.SDK_INT >= 21) {
            CharSequence existing = targetNode.getText();
            String currentStr = (existing != null) ? existing.toString() : "";
            Bundle args = new Bundle();
            args.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, currentStr + text);
            success = targetNode.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args);
        }

        if (success && autoSend) {
            final AccessibilityNodeInfo nodeForIme = AccessibilityNodeInfo.obtain(targetNode);
            new Handler(Looper.getMainLooper()).postDelayed(new Runnable() {
                @Override
                public void run() {
                    clickSendButtonInMainApp(nodeForIme);
                    try {
                        nodeForIme.recycle();
                    } catch (Exception ignored) {}
                }
            }, 180);
        }
        return success;
    }

    private static AccessibilityNodeInfo findFocusedInRoot(AccessibilityNodeInfo root) {
        if (root == null) {
            return null;
        }
        AccessibilityNodeInfo focused = root.findFocus(AccessibilityNodeInfo.FOCUS_INPUT);
        if (focused != null && focused.isEditable()) {
            return focused;
        }
        if (lastFocusedNode != null && !isNodeInsidePopupWindow(lastFocusedNode)) {
            try {
                if (lastFocusedNode.refresh() && lastFocusedNode.isEditable() && lastFocusedNode.isFocused()) {
                    return AccessibilityNodeInfo.obtain(lastFocusedNode);
                }
            } catch (Exception ignored) {}
        }
        return null;
    }

    private static AccessibilityNodeInfo scanBottomInputInRoot(AccessibilityNodeInfo root) {
        if (root == null) {
            return null;
        }
        List<AccessibilityNodeInfo> candidates = new ArrayList<AccessibilityNodeInfo>();
        collectEditableNodes(root, candidates);

        if (candidates.isEmpty()) {
            return null;
        }

        AccessibilityNodeInfo bestNode = null;
        int maxBottomY = -1;
        Rect rect = new Rect();

        for (int i = 0; i < candidates.size(); i++) {
            AccessibilityNodeInfo node = candidates.get(i);
            node.getBoundsInScreen(rect);
            if (rect.bottom > maxBottomY && rect.width() > 0 && rect.height() > 0) {
                if (bestNode != null) {
                    try {
                        bestNode.recycle();
                    } catch (Exception ignored) {}
                }
                bestNode = node;
                maxBottomY = rect.bottom;
            } else {
                try {
                    node.recycle();
                } catch (Exception ignored) {}
            }
        }
        return bestNode;
    }

    private static void collectEditableNodes(AccessibilityNodeInfo node, List<AccessibilityNodeInfo> outList) {
        if (node == null) {
            return;
        }
        boolean isVisible = true;
        if (Build.VERSION.SDK_INT >= 18) {
            isVisible = node.isVisibleToUser();
        }
        if (isVisible && node.isEnabled() && node.isEditable()) {
            outList.add(AccessibilityNodeInfo.obtain(node));
        }

        int count = node.getChildCount();
        for (int i = 0; i < count; i++) {
            AccessibilityNodeInfo child = node.getChild(i);
            if (child != null) {
                collectEditableNodes(child, outList);
                try {
                    child.recycle();
                } catch (Exception ignored) {}
            }
        }
    }

    private static void clickSendButtonInMainApp(AccessibilityNodeInfo inputNode) {
        if (instance == null) {
            return;
        }

        // Chỉ tìm nút Gửi trong đúng cửa sổ app chính, tuyệt đối không bấm sang Pop-up
        AccessibilityNodeInfo mainRoot = getMainFullscreenAppRoot();
        if (mainRoot != null) {
            boolean clicked = searchAndClickSend(mainRoot);
            try {
                mainRoot.recycle();
            } catch (Exception ignored) {}
            if (clicked) {
                return;
            }
        }

        if (inputNode != null && Build.VERSION.SDK_INT >= 30) {
            inputNode.performAction(16908372);
        }
    }

    private static boolean searchAndClickSend(AccessibilityNodeInfo node) {
        if (node == null) {
            return false;
        }

        if (isSendNode(node)) {
            if (node.isClickable()) {
                return node.performAction(AccessibilityNodeInfo.ACTION_CLICK);
            }
            AccessibilityNodeInfo parent = node.getParent();
            int depth = 0;
            while (parent != null && depth < 3) {
                if (parent.isClickable()) {
                    return parent.performAction(AccessibilityNodeInfo.ACTION_CLICK);
                }
                parent = parent.getParent();
                depth++;
            }
        }

        int count = node.getChildCount();
        for (int i = 0; i < count; i++) {
            AccessibilityNodeInfo child = node.getChild(i);
            if (child != null) {
                boolean clicked = searchAndClickSend(child);
                try {
                    child.recycle();
                } catch (Exception ignored) {}
                if (clicked) {
                    return true;
                }
            }
        }
        return false;
    }

    private static boolean isSendNode(AccessibilityNodeInfo node) {
        if (node.isEditable()) {
            return false;
        }
        CharSequence desc = node.getContentDescription();
        CharSequence txt = node.getText();
        String viewId = (Build.VERSION.SDK_INT >= 18) ? node.getViewIdResourceName() : null;

        if (matchesSendKeyword(desc) || matchesSendKeyword(txt)) {
            return true;
        }
        if (viewId != null) {
            String lowerId = viewId.toLowerCase(Locale.ROOT);
            if (lowerId.contains("send") || lowerId.contains("btn_submit")) {
                return true;
            }
        }
        return false;
    }

    private static boolean matchesSendKeyword(CharSequence cs) {
        if (cs == null) {
            return false;
        }
        String s = cs.toString().trim().toLowerCase(Locale.ROOT);
        return s.equals("gửi")
                || s.equals("send")
                || s.equals("gửi tin nhắn")
                || s.equals("send message")
                || s.startsWith("gửi ")
                || s.startsWith("send ");
    }
}
