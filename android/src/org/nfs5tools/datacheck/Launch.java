package org.nfs5tools.datacheck;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.net.Uri;
import android.text.InputType;
import android.util.JsonReader;
import android.util.JsonToken;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import java.io.IOException;
import java.io.StringReader;
import java.util.ArrayList;
import java.util.List;

/** Delegate to installed applications. No code or launch strings are loaded from the folder. */
final class Launch {
    private static final String OPEN = "org.nfs5tools.action.OPEN_GAME";
    private static final String GN = "app.gamenative";
    private static final String BOOKMARK = "custom_game";
    private final Activity owner;
    private final SharedPreferences preferences;
    private final Runnable refresh;

    Launch(Activity owner, Runnable refresh) {
        this.owner = owner;
        this.preferences = owner.getSharedPreferences("target", Activity.MODE_PRIVATE);
        this.refresh = refresh;
    }

    // Some versions store a bare integer. Only a top-level numeric appId is used in JSON.
    static int metadata(String text) {
        if (text == null) return 0;
        text = text.trim();
        if (!text.startsWith("{")) return Inspector.id(text);
        try (JsonReader json = new JsonReader(new StringReader(text))) {
            json.beginObject();
            int id = 0;
            while (json.hasNext()) {
                if (!"appId".equals(json.nextName())) {
                    json.skipValue();
                } else {
                    if (id != 0 || json.peek() != JsonToken.NUMBER) return 0;
                    id = Inspector.id(json.nextString());
                    if (id == 0) return 0;
                }
            }
            json.endObject();
            return json.peek() == JsonToken.END_DOCUMENT ? id : 0;
        } catch (IOException | RuntimeException unreadable) {
            return 0;
        }
    }

    int saved() { return preferences.getInt(BOOKMARK, 0); }

    void forget() {
        preferences.edit().remove(BOOKMARK).apply();
        refresh.run();
    }

    private void explain(int message) {
        new AlertDialog.Builder(owner).setMessage(message)
                .setPositiveButton(android.R.string.ok, null).show();
    }

    private boolean send(Intent request, int error) {
        try {
            owner.startActivity(request);
            return true;
        } catch (ActivityNotFoundException | SecurityException missing) {
            explain(error);
            return false;
        }
    }

    void gameNative(int suggested) {
        int pad = Math.round(22 * owner.getResources().getDisplayMetrics().density);
        LinearLayout fields = new LinearLayout(owner);
        fields.setOrientation(LinearLayout.VERTICAL);
        fields.setPadding(pad, 0, pad, 0);
        EditText number = new EditText(owner);
        number.setHint(R.string.id_hint);
        number.setInputType(InputType.TYPE_CLASS_NUMBER);
        if (suggested > 0) number.setText(String.valueOf(suggested));
        fields.addView(number);
        CheckBox keep = new CheckBox(owner);
        keep.setText(R.string.keep);
        keep.setChecked(suggested > 0 && saved() == suggested);
        fields.addView(keep);
        AlertDialog dialog = new AlertDialog.Builder(owner)
                .setTitle(R.string.gn).setMessage(R.string.gn_note)
                .setView(fields).setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(R.string.open, null).create();
        dialog.show();
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            int id = Inspector.id(number.getText().toString());
            if (id == 0) {
                number.setError(owner.getString(R.string.bad_id));
                return;
            }
            Intent request = new Intent("app.gamenative.LAUNCH_GAME")
                    .setClassName(GN, GN + ".MainActivity")
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP)
                    .putExtra("app_id", id).putExtra("game_source", "CUSTOM_GAME");
            if (send(request, R.string.no_gn)) {
                if (keep.isChecked()) {
                    preferences.edit().putInt(BOOKMARK, id).apply();
                    refresh.run();
                } else if (saved() == id) forget();
                dialog.dismiss();
            }
        });
    }

    void compatible(Uri tree) {
        // The URI is a reference, never a delegated permission. The receiver must have its own access.
        Intent query = new Intent(OPEN);
        List<ComponentName> targets = new ArrayList<>();
        List<String> labels = new ArrayList<>();
        for (ResolveInfo hit : owner.getPackageManager().queryIntentActivities(
                query, PackageManager.MATCH_DEFAULT_ONLY)) {
            ActivityInfo app = hit.activityInfo;
            if (app == null || !app.exported || !app.enabled || app.permission != null) continue;
            ComponentName name = new ComponentName(app.packageName, app.name);
            if (targets.contains(name)) continue;
            targets.add(name);
            labels.add(name.flattenToShortString());
        }
        if (targets.isEmpty()) { explain(R.string.no_engine); return; }
        new AlertDialog.Builder(owner).setTitle(R.string.pick_engine)
                .setNegativeButton(android.R.string.cancel, null)
                .setItems(labels.toArray(new String[0]), (d, i) -> {
                    Intent request = new Intent(OPEN).setComponent(targets.get(i))
                            .putExtra("tree_uri", tree.toString()).putExtra("protocol", 1);
                    new AlertDialog.Builder(owner).setTitle(R.string.confirm)
                            .setMessage(owner.getString(R.string.reference, labels.get(i)))
                            .setNegativeButton(android.R.string.cancel, null)
                            .setPositiveButton(R.string.open, (p, which) -> send(request, R.string.no_engine))
                            .show();
                }).show();
    }
}
