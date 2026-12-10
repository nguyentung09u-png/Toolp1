package tangai.v1.logic;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.widget.Toast;
import tangai.v1.service.AutoPasteAccessibilityService;

public class PasteHelper {

    public static void copyAndAutoPaste(Context context, String text, boolean autoSend) {
        if (text == null) {
            return;
        }
        ClipboardManager clipboard = (ClipboardManager) context.getSystemService(Context.CLIPBOARD_SERVICE);
        if (clipboard != null) {
            ClipData clip = ClipData.newPlainText("QuickPaste", text);
            clipboard.setPrimaryClip(clip);
        }

        boolean pasted = AutoPasteAccessibilityService.pasteTextToFocusedInput(text, autoSend);
        if (!pasted) {
            Toast.makeText(context, "Đã sao chép: " + text, Toast.LENGTH_SHORT).show();
        }
    }
}
