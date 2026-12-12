package org.nfs5tools.datacheck;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.provider.DocumentsContract;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final int PICK = 51, INK = 0xffe8f2f8, MUTED = 0xffa5bdcd;
    private static final int MINT = 0xff6ce5c1, WARN = 0xffffc47e;
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final CancellationSignal cancel = new CancellationSignal();
    private Button choose;
    private TextView status;
    private LinearLayout body;
    private Launch launcher;
    private LinearLayout bookmark;
    private Selection displayed;

    private static final class Selection {
        final Uri root;
        final Inspector.Report report;
        final int gameId;

        Selection(Uri root, Tree tree) throws IOException {
            this.root = root;
            this.report = Inspector.inspect(tree);
            this.gameId = report.basics == 4 ? Launch.metadata(Inspector.gameMetadata(tree)) : 0;
        }
    }
    private Uri pending;

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private GradientDrawable shape(int color) {
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(color);
        bg.setCornerRadius(dp(14));
        return bg;
    }

    private TextView line(LinearLayout parent, int string, int size, int color, boolean bold) {
        TextView v = new TextView(this);
        if (string != 0) v.setText(string);
        v.setTextSize(size);
        v.setTextColor(color);
        if (bold) v.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        v.setPadding(0, dp(4), 0, dp(4));
        parent.addView(v);
        return v;
    }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setClipToPadding(false);
        scroll.setOnApplyWindowInsetsListener((v, edges) -> {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets pad = edges.getInsets(android.view.WindowInsets.Type.systemBars()
                        | android.view.WindowInsets.Type.displayCutout());
                v.setPadding(pad.left, pad.top, pad.right, pad.bottom);
            }
            return edges;
        });
        LinearLayout column = new LinearLayout(this);
        column.setOrientation(LinearLayout.VERTICAL);
        int margin = dp(22);
        column.setPadding(margin, dp(25), margin, margin);
        int width = getResources().getConfiguration().screenWidthDp > 620 ? dp(600) : -1;
        scroll.addView(column, new FrameLayout.LayoutParams(width, -2, Gravity.CENTER_HORIZONTAL));
        line(column, R.string.label, 13, MINT, true).setLetterSpacing(.14f);
        TextView title = line(column, R.string.title, 30, INK, true);
        if (android.os.Build.VERSION.SDK_INT >= 28) title.setAccessibilityHeading(true);
        line(column, R.string.hint, 16, MUTED, false).setLineSpacing(dp(2), 1f);
        choose = new Button(this);
        choose.setText(R.string.action);
        choose.setAllCaps(false);
        choose.setTextSize(17);
        choose.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        choose.setTextColor(0xff06241d);
        choose.setBackground(shape(MINT));
        choose.setMinHeight(dp(54));
        choose.setOnClickListener(view -> chooseFolder());
        LinearLayout.LayoutParams buttonSize = new LinearLayout.LayoutParams(-1, -2);
        buttonSize.setMargins(0, dp(18), 0, dp(6));
        column.addView(choose, buttonSize);
        line(column, R.string.privacy, 13, MUTED, false).setGravity(Gravity.CENTER);
        launcher = new Launch(this, this::refreshBookmark);
        bookmark = new LinearLayout(this);
        bookmark.setOrientation(LinearLayout.VERTICAL);
        column.addView(bookmark);
        refreshBookmark();
        status = line(column, 0, 18, MINT, true);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        status.setPadding(0, dp(16), 0, dp(10));
        body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        column.addView(body);
        setContentView(scroll);
        Object prior = getLastNonConfigurationInstance();
        if (prior instanceof Selection) show((Selection) prior);
        else if (prior instanceof Uri) inspect((Uri) prior);
    }

    private void chooseFolder() {
        Intent request = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
        request.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        request.putExtra(Intent.EXTRA_LOCAL_ONLY, true);
        try {
            startActivityForResult(request, PICK);
        } catch (ActivityNotFoundException | SecurityException unavailable) {
            message(R.string.fail);
        }
    }

    private void message(int text) {
        displayed = null;
        body.removeAllViews();
        refreshBookmark();
        status.setTextColor(text == R.string.fail ? WARN : MUTED);
        status.setText(text);
    }

    @Override protected void onActivityResult(int request, int result, Intent intent) {
        super.onActivityResult(request, result, intent);
        if (request != PICK) return;
        if (result != RESULT_OK) {
            message(R.string.cancel);
            return;
        }
        Uri uri = intent == null ? null : intent.getData();
        if (uri == null || !"content".equals(uri.getScheme()) || !DocumentsContract.isTreeUri(uri)) {
            message(R.string.fail);
            return;
        }
        inspect(uri);
    }

    private void inspect(Uri root) {
        pending = root;
        choose.setEnabled(false);
        choose.setAlpha(.55f);
        message(R.string.busy);
        worker.execute(() -> {
            try {
                Selection report = new Selection(root, new Tree(getContentResolver(), root, cancel));
                runOnUiThread(() -> { if (!cancel.isCanceled()) show(report); });
            } catch (RuntimeException | IOException unavailable) {
                runOnUiThread(() -> { if (!cancel.isCanceled()) show(null); });
            }
        });
    }

    private void row(LinearLayout parent, int name, String value) {
        LinearLayout pair = new LinearLayout(this);
        pair.setGravity(Gravity.CENTER_VERTICAL);
        TextView key = line(pair, name, 15, MUTED, false);
        key.setLayoutParams(new LinearLayout.LayoutParams(0, -2, 1));
        TextView score = line(pair, 0, 16, INK, true);
        score.setText(value);
        pair.setPadding(0, dp(2), 0, dp(2));
        parent.addView(pair);
    }

    private String known(String version) {
        return "unknown".equals(version) ? getString(R.string.unmatched) : version;
    }

    private void action(LinearLayout parent, String label, boolean accent, Runnable task) {
        Button b = new Button(this);
        b.setAllCaps(false);
        b.setText(label);
        b.setTextColor(accent ? 0xff06241d : MINT);
        b.setTextSize(16);
        b.setMinHeight(dp(48));
        b.setPadding(dp(10), dp(8), dp(10), dp(8));
        b.setBackground(shape(accent ? MINT : 0xff193444));
        b.setOnClickListener(v -> task.run());
        LinearLayout.LayoutParams size = new LinearLayout.LayoutParams(-1, -2);
        size.setMargins(0, dp(8), 0, 0);
        parent.addView(b, size);
    }

    private void refreshBookmark() {
        bookmark.removeAllViews();
        int game = launcher.saved();
        if (game > 0 && displayed == null && pending == null) {
            action(bookmark, getString(R.string.resume, String.valueOf(game)), false,
                    () -> launcher.gameNative(game));
            action(bookmark, getString(R.string.forget), false, launcher::forget);
        }
    }

    private void show(Selection selection) {
        pending = null;
        choose.setEnabled(true);
        choose.setAlpha(1f);
        choose.setText(R.string.again);
        if (selection == null) { message(R.string.fail); return; }
        displayed = selection;
        refreshBookmark();
        Inspector.Report r = selection.report;
        status.setTextColor(r.basics == 4 ? MINT : WARN);
        status.setText(r.basics == 4 ? R.string.complete : R.string.incomplete);
        body.removeAllViews();
        if (r.basics == 4) {
            if (r.conflict || "unknown".equals(r.version)) {
                line(body, R.string.trust, 14, WARN, true);
            }
            action(body, getString(R.string.gn), true, () -> launcher.gameNative(selection.gameId));
            action(body, getString(R.string.engine), false, () -> launcher.compatible(selection.root));
            line(body, R.string.runtime, 14, MUTED, false).setPadding(0, dp(9), 0, dp(12));
        }
        LinearLayout group = new LinearLayout(this);
        group.setOrientation(LinearLayout.VERTICAL);
        group.setBackground(shape(0xff122736));
        group.setPadding(dp(16), dp(10), dp(16), dp(10));
        body.addView(group);
        row(group, R.string.sample, known(r.version));
        row(group, R.string.tag, known(r.label));
        row(group, R.string.basics, r.basics + " / 4");
        row(group, R.string.tracks, r.tracks + " / 15");
        row(group, R.string.movies, r.movies + " / 4");
        row(group, R.string.tables, r.tables + " / 3");
        row(group, R.string.fonts, r.fonts + " / 15");
        row(group, R.string.layouts, r.layouts + " / 9");
        row(group, R.string.pages, String.valueOf(r.pages));
        if (r.conflict) line(body, R.string.mismatch, 15, WARN, true);
        line(body, R.string.details, 14, MUTED, false).setPadding(0, dp(14), 0, dp(8));
    }

    @Override public Object onRetainNonConfigurationInstance() {
        return pending == null ? displayed : pending;
    }

    @Override protected void onDestroy() {
        cancel.cancel();
        worker.shutdownNow();
        super.onDestroy();
    }
}
