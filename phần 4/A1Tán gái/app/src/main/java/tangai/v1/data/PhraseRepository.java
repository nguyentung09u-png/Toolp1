package tangai.v1.data;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Environment;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONObject;

public class PhraseRepository {
    private static final String PREF_NAME = "quick_paste_tabs_prefs";
    private static final String KEY_TABS = "dynamic_tabs_v1";
    private static final String KEY_OLD_TAB_PREFIX = "phrases_tab_";
    private static final String KEY_SETUPS = "saved_setups_v2";
    private static final String BACKUP_FILE_NAME = "QuickPaste_Backup.json";

    private static JSONArray ensureTabsArray(Context context) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        String raw = prefs.getString(KEY_TABS, null);
        if (raw != null) {
            try {
                JSONArray arr = new JSONArray(raw);
                if (arr.length() > 0) {
                    return arr;
                }
            } catch (Exception ignored) {}
        }

        JSONArray tabs = new JSONArray();
        try {
            JSONObject t1 = new JSONObject();
            t1.put("id", "tab_1");
            t1.put("name", "Tab 1");
            String old1 = prefs.getString(KEY_OLD_TAB_PREFIX + 1, null);
            if (old1 != null) {
                t1.put("phrases", new JSONArray(old1));
            } else {
                JSONArray p1 = new JSONArray();
                p1.put("Xin chào! Tôi có thể giúp gì cho bạn?");
                p1.put("Vui lòng chờ một chút nhé.");
                p1.put("Cảm ơn bạn đã liên hệ!");
                p1.put("Đã xác nhận thông tin.");
                p1.put("Gửi giúp mình địa chỉ và số điện thoại nhé.");
                t1.put("phrases", p1);
            }
            tabs.put(t1);

            JSONObject t2 = new JSONObject();
            t2.put("id", "tab_2");
            t2.put("name", "Tab 2");
            String old2 = prefs.getString(KEY_OLD_TAB_PREFIX + 2, null);
            if (old2 != null) {
                t2.put("phrases", new JSONArray(old2));
            } else {
                JSONArray p2 = new JSONArray();
                p2.put("Hôm nay của bạn thế nào?");
                p2.put("Nghe thú vị đấy, kể thêm đi!");
                p2.put("Haha chuẩn luôn á.");
                p2.put("Cuối tuần này bạn rảnh không?");
                t2.put("phrases", p2);
            }
            tabs.put(t2);

            prefs.edit().putString(KEY_TABS, tabs.toString()).apply();
        } catch (Exception e) {
            e.printStackTrace();
        }
        return tabs;
    }

    private static void saveTabsArray(Context context, JSONArray tabs, boolean triggerBackup) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        prefs.edit().putString(KEY_TABS, tabs.toString()).apply();
        if (triggerBackup) {
            writeBackupToDownloadsSilent(context);
        }
    }

    public static String getTabsJson(Context context) {
        return ensureTabsArray(context).toString();
    }

    public static String createTab(Context context, String name) {
        if (name == null || name.trim().length() == 0) {
            return "";
        }
        try {
            JSONArray tabs = ensureTabsArray(context);
            String newId = "tab_" + System.currentTimeMillis();
            JSONObject obj = new JSONObject();
            obj.put("id", newId);
            obj.put("name", name.trim());
            obj.put("phrases", new JSONArray());
            tabs.put(obj);
            saveTabsArray(context, tabs, true);
            return newId;
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }

    public static void renameTab(Context context, String tabId, String newName) {
        if (tabId == null || newName == null || newName.trim().length() == 0) {
            return;
        }
        try {
            JSONArray tabs = ensureTabsArray(context);
            for (int i = 0; i < tabs.length(); i++) {
                JSONObject obj = tabs.getJSONObject(i);
                if (tabId.equals(obj.optString("id"))) {
                    obj.put("name", newName.trim());
                    break;
                }
            }
            saveTabsArray(context, tabs, true);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void deleteTab(Context context, String tabId) {
        if (tabId == null) {
            return;
        }
        try {
            JSONArray tabs = ensureTabsArray(context);
            if (tabs.length() <= 1) {
                return;
            }
            JSONArray updated = new JSONArray();
            for (int i = 0; i < tabs.length(); i++) {
                JSONObject obj = tabs.getJSONObject(i);
                if (!tabId.equals(obj.optString("id"))) {
                    updated.put(obj);
                }
            }
            saveTabsArray(context, updated, true);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static String getPhrasesAsJson(Context context, String tabId) {
        try {
            JSONArray tabs = ensureTabsArray(context);
            for (int i = 0; i < tabs.length(); i++) {
                JSONObject obj = tabs.getJSONObject(i);
                if (tabId != null && tabId.equals(obj.optString("id"))) {
                    return obj.getJSONArray("phrases").toString();
                }
            }
            if (tabs.length() > 0) {
                return tabs.getJSONObject(0).getJSONArray("phrases").toString();
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return "[]";
    }

    public static void addPhrase(Context context, String tabId, String text) {
        if (tabId == null || text == null || text.trim().length() == 0) {
            return;
        }
        try {
            JSONArray tabs = ensureTabsArray(context);
            for (int i = 0; i < tabs.length(); i++) {
                JSONObject obj = tabs.getJSONObject(i);
                if (tabId.equals(obj.optString("id"))) {
                    JSONArray phrases = obj.getJSONArray("phrases");
                    phrases.put(text.trim());
                    saveTabsArray(context, tabs, true);
                    return;
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void removePhrase(Context context, String tabId, int index) {
        if (tabId == null) {
            return;
        }
        try {
            JSONArray tabs = ensureTabsArray(context);
            for (int i = 0; i < tabs.length(); i++) {
                JSONObject obj = tabs.getJSONObject(i);
                if (tabId.equals(obj.optString("id"))) {
                    JSONArray phrases = obj.getJSONArray("phrases");
                    JSONArray updated = new JSONArray();
                    for (int j = 0; j < phrases.length(); j++) {
                        if (j != index) {
                            updated.put(phrases.getString(j));
                        }
                    }
                    obj.put("phrases", updated);
                    saveTabsArray(context, tabs, true);
                    return;
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    // --- Quản lý các bộ Setup ---
    public static String getSetupsJson(Context context) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        return prefs.getString(KEY_SETUPS, "[]");
    }

    public static void saveSetup(Context context, String name, String stepsJsonArray) {
        try {
            JSONArray setups = new JSONArray(getSetupsJson(context));
            JSONArray steps = new JSONArray(stepsJsonArray);

            JSONObject item = new JSONObject();
            item.put("name", name);
            item.put("steps", steps);

            setups.put(item);
            saveSetupsArray(context, setups);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void updateSetup(Context context, int setupIndex, String name, String stepsJsonArray) {
        try {
            JSONArray setups = new JSONArray(getSetupsJson(context));
            if (setupIndex < 0 || setupIndex >= setups.length()) {
                saveSetup(context, name, stepsJsonArray);
                return;
            }
            JSONArray steps = new JSONArray(stepsJsonArray);
            JSONObject item = new JSONObject();
            item.put("name", name);
            item.put("steps", steps);

            setups.put(setupIndex, item);
            saveSetupsArray(context, setups);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void moveSetup(Context context, int fromIndex, int toIndex) {
        try {
            JSONArray setups = new JSONArray(getSetupsJson(context));
            int len = setups.length();
            if (fromIndex < 0 || fromIndex >= len || toIndex < 0 || toIndex >= len || fromIndex == toIndex) {
                return;
            }
            List<JSONObject> tempList = new ArrayList<JSONObject>();
            for (int i = 0; i < len; i++) {
                tempList.add(setups.getJSONObject(i));
            }
            JSONObject moved = tempList.remove(fromIndex);
            tempList.add(toIndex, moved);

            JSONArray updated = new JSONArray();
            for (int i = 0; i < tempList.size(); i++) {
                updated.put(tempList.get(i));
            }
            saveSetupsArray(context, updated);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void deleteSetup(Context context, int index) {
        deleteSetupsBatch(context, "[" + index + "]");
    }

    public static void deleteSetupsBatch(Context context, String indicesJsonArray) {
        try {
            JSONArray idxArr = new JSONArray(indicesJsonArray);
            Set<Integer> removeSet = new HashSet<Integer>();
            for (int i = 0; i < idxArr.length(); i++) {
                removeSet.add(Integer.valueOf(idxArr.getInt(i)));
            }

            JSONArray setups = new JSONArray(getSetupsJson(context));
            JSONArray updated = new JSONArray();
            for (int i = 0; i < setups.length(); i++) {
                if (!removeSet.contains(Integer.valueOf(i))) {
                    updated.put(setups.get(i));
                }
            }
            saveSetupsArray(context, updated);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void saveSetupsArray(Context context, JSONArray setups) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        prefs.edit().putString(KEY_SETUPS, setups.toString()).apply();
        writeBackupToDownloadsSilent(context);
    }

    // --- Xuất & Nhập file .json ---
    public static String exportAllAsPrettyJson(Context context) {
        try {
            JSONObject root = new JSONObject();
            root.put("version", 2);
            root.put("exportedAt", new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(new Date()));
            root.put("tabs", ensureTabsArray(context));
            root.put("setups", new JSONArray(getSetupsJson(context)));
            String pretty = root.toString(2);
            writeBackupToDownloadsSilent(context, pretty);
            return pretty;
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }

    public static String exportJsonFileToDownloads(Context context) {
        String pretty = exportAllAsPrettyJson(context);
        if (pretty.length() == 0) {
            return "";
        }
        try {
            File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            if (!dir.exists()) {
                dir.mkdirs();
            }
            String stamp = new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(new Date());
            String fileName = "QuickPaste_" + stamp + ".json";
            File file = new File(dir, fileName);
            FileOutputStream fos = new FileOutputStream(file);
            fos.write(pretty.getBytes("UTF-8"));
            fos.flush();
            fos.close();
            return file.getAbsolutePath();
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }

    public static boolean importAllFromJson(Context context, String rawJson) {
        if (rawJson == null || rawJson.trim().length() == 0) {
            return false;
        }
        try {
            JSONObject root = new JSONObject(rawJson.trim());
            SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
            SharedPreferences.Editor editor = prefs.edit();

            boolean hasValidKey = false;
            if (root.has("tabs")) {
                editor.putString(KEY_TABS, root.getJSONArray("tabs").toString());
                hasValidKey = true;
            } else if (root.has("tab1") || root.has("tab2")) {
                JSONArray migrated = new JSONArray();
                if (root.has("tab1")) {
                    JSONObject t1 = new JSONObject();
                    t1.put("id", "tab_1");
                    t1.put("name", "Tab 1");
                    t1.put("phrases", root.getJSONArray("tab1"));
                    migrated.put(t1);
                }
                if (root.has("tab2")) {
                    JSONObject t2 = new JSONObject();
                    t2.put("id", "tab_2");
                    t2.put("name", "Tab 2");
                    t2.put("phrases", root.getJSONArray("tab2"));
                    migrated.put(t2);
                }
                if (migrated.length() > 0) {
                    editor.putString(KEY_TABS, migrated.toString());
                    hasValidKey = true;
                }
            }

            if (root.has("setups")) {
                editor.putString(KEY_SETUPS, root.getJSONArray("setups").toString());
                hasValidKey = true;
            }

            if (!hasValidKey) {
                return false;
            }

            editor.apply();
            writeBackupToDownloadsSilent(context);
            return true;
        } catch (Exception e) {
            e.printStackTrace();
            return false;
        }
    }

    public static String readBackupFromDownloads() {
        try {
            File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            File file = new File(dir, BACKUP_FILE_NAME);
            if (!file.exists()) {
                return "";
            }
            FileInputStream fis = new FileInputStream(file);
            byte[] data = new byte[(int) file.length()];
            int readBytes = fis.read(data);
            fis.close();
            if (readBytes > 0) {
                return new String(data, "UTF-8");
            }
        } catch (Exception ignored) {}
        return "";
    }

    private static void writeBackupToDownloadsSilent(Context context) {
        try {
            JSONObject root = new JSONObject();
            root.put("version", 2);
            root.put("tabs", ensureTabsArray(context));
            root.put("setups", new JSONArray(getSetupsJson(context)));
            writeBackupToDownloadsSilent(context, root.toString(2));
        } catch (Exception ignored) {}
    }

    private static void writeBackupToDownloadsSilent(Context context, String content) {
        try {
            File dir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS);
            if (!dir.exists()) {
                dir.mkdirs();
            }
            File file = new File(dir, BACKUP_FILE_NAME);
            FileOutputStream fos = new FileOutputStream(file);
            fos.write(content.getBytes("UTF-8"));
            fos.flush();
            fos.close();
        } catch (Exception ignored) {}
    }

    // --- Lưu trữ file .txt đang đọc trên Panel ---
    public static void saveLoadedTxt(Context context, String fileName, String content) {
        try {
            JSONObject obj = new JSONObject();
            obj.put("name", fileName != null ? fileName : "document.txt");
            obj.put("content", content != null ? content : "");
            SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
            prefs.edit().putString("loaded_txt_doc_v1", obj.toString()).apply();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static String getLoadedTxtJson(Context context) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        return prefs.getString("loaded_txt_doc_v1", "{\"name\":\"\",\"content\":\"\"}");
    }

    public static void clearLoadedTxt(Context context) {
        SharedPreferences prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        prefs.edit().remove("loaded_txt_doc_v1").apply();
    }
}