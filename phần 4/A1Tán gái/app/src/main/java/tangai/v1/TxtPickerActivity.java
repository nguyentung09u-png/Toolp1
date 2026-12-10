package tangai.v1;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.provider.OpenableColumns;
import android.widget.Toast;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import tangai.v1.data.PhraseRepository;
import tangai.v1.service.FloatingOverlayService;

public class TxtPickerActivity extends Activity {
    private static final int REQ_PICK_TXT = 2001;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType("text/plain");
        String[] extraMimes = {"text/plain", "text/*"};
        intent.putExtra(Intent.EXTRA_MIME_TYPES, extraMimes);

        try {
            startActivityForResult(Intent.createChooser(intent, "Chọn file văn bản (.txt)"), REQ_PICK_TXT);
        } catch (Exception e) {
            Toast.makeText(this, "Không mở được trình chọn file", Toast.LENGTH_SHORT).show();
            finish();
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_PICK_TXT && resultCode == Activity.RESULT_OK && data != null && data.getData() != null) {
            Uri uri = data.getData();
            String fileName = queryFileName(uri);
            String content = readTextFromUri(uri);
            PhraseRepository.saveLoadedTxt(this, fileName, content);

            Intent syncIntent = new Intent(this, FloatingOverlayService.class);
            syncIntent.setAction(FloatingOverlayService.ACTION_SYNC_PANEL);
            startService(syncIntent);
        }
        finish();
    }

    private String queryFileName(Uri uri) {
        String name = "document.txt";
        try {
            Cursor cursor = getContentResolver().query(uri, null, null, null, null);
            if (cursor != null) {
                int nameIndex = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                if (cursor.moveToFirst() && nameIndex >= 0) {
                    name = cursor.getString(nameIndex);
                }
                cursor.close();
            }
        } catch (Exception ignored) {}
        return name;
    }

    private String readTextFromUri(Uri uri) {
        try {
            InputStream is = getContentResolver().openInputStream(uri);
            if (is == null) return "";
            ByteArrayOutputStream buffer = new ByteArrayOutputStream();
            byte[] chunk = new byte[4096];
            int bytesRead;
            while ((bytesRead = is.read(chunk)) != -1) {
                buffer.write(chunk, 0, bytesRead);
            }
            is.close();
            return buffer.toString("UTF-8");
        } catch (Exception e) {
            return "Lỗi đọc file: " + e.getMessage();
        }
    }
}
