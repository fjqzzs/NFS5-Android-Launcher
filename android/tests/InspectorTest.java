package org.nfs5tools.datacheck;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/** Run with a plain JVM. All files are synthetic in-memory fixtures. */
public final class InspectorTest {
    private static final int SIZE = 2129965;

    private static void expect(boolean condition, String reason) {
        if (!condition) throw new AssertionError(reason);
    }

    private static final class Item implements Inspector.Node {
        private final Map<String, Item> children = new HashMap<>();
        private final byte[] bytes;
        int reads;
        int closes;
        int pageChecks;
        boolean denied;
        boolean stalled;

        Item() { this(null); }
        Item(byte[] data) { bytes = data; }

        Item dir(String name) {
            Item folder = new Item();
            children.put(name, folder);
            return folder;
        }

        Item put(String name, byte[] data) {
            Item file = new Item(data);
            children.put(name, file);
            return file;
        }

        Item text(String name, String content) {
            return put(name, content.getBytes(StandardCharsets.US_ASCII));
        }

        void add(String names, String suffix) {
            for (String name : names.split(" ")) text(name + suffix, "x");
        }

        @Override public Item child(String name) {
            expect(directory(), "descended into a file");
            expect(!name.contains("/") && !name.contains("\\") && !name.equals(".."), "not a direct child");
            expect(!name.equals("SaveData") && !name.equals("texpack"), "private or legacy folder");
            return children.get(name);
        }

        @Override public boolean directory() { return bytes == null; }

        @Override public boolean nonEmpty() {
            return directory() ? !children.isEmpty() : bytes.length > 0;
        }

        @Override public InputStream open() throws IOException {
            expect(!directory(), "opened a directory");
            if (denied) throw new IOException("unavailable");
            return new ByteArrayInputStream(bytes) {
                @Override public int read(byte[] out, int offset, int count) {
                    if (stalled) return 0;
                    // Deliberately split even the short version label.
                    int n = super.read(out, offset, Math.min(count, bytes.length < 64 ? 1 : 1009));
                    if (n > 0) reads += n;
                    return n;
                }
                @Override public int read() {
                    int value = super.read();
                    if (value >= 0) reads++;
                    return value;
                }
                @Override public void close() throws IOException {
                    closes++;
                    super.close();
                }
            };
        }

        @Override public int countPages() {
            expect(directory(), "counted a page file as a folder");
            pageChecks++;
            int count = 0;
            for (Map.Entry<String, Item> entry : children.entrySet()) {
                if (!entry.getValue().directory() && entry.getKey().endsWith(".png")) count++;
            }
            return count;
        }
    }

    private static void reject(Inspector.Node root) {
        try {
            Inspector.inspect(root);
            throw new AssertionError("expected an I/O failure");
        } catch (IOException expected) {
            // The provider failed. The caller must not display a complete report.
        }
    }

    private static void wrongTypesAndEmptyData() throws IOException {
        reject(null);
        reject(new Item(new byte[] {1}));
        Item root = new Item();
        Inspector.Report empty = Inspector.inspect(root);
        expect(empty.basics == 0 && empty.tracks == 0 && empty.movies == 0 && empty.pages == 0, "empty");
        expect(empty.tables == 0 && empty.layouts == 0 && empty.fonts == 0, "no language assets");
        expect(empty.version.equals("unknown") && empty.label.equals("unknown") && !empty.conflict, "no version");
        root.dir("Porsche.exe");
        root.text("install.txt", "");
        root.dir("FEData");
        root.text("GameData", "x");
        root.text("texpack-local", "x");
        root.dir("version.txt");
        Inspector.Report wrong = Inspector.inspect(root);
        expect(wrong.basics == 0 && wrong.pages == 0 && wrong.label.equals("unknown"), "types");
        Item exe = root.text("Porsche.exe", "");
        root.text("install.txt", "x");
        root.dir("GameData").text("Track", "x");
        expect(Inspector.inspect(root).basics == 2 && exe.closes == 0, "nonempty checks");
    }

    private static void inventory() throws IOException {
        Item root = new Item();
        Item exe = root.text("Porsche.exe", "fixture");
        Item label = root.text("version.txt", "3.5\0\r\n");
        Item install = root.text("install.txt", "x");
        Item front = root.dir("FEData");
        Item data = root.dir("GameData");
        Item movies = front.dir("Movies");
        movies.add("er1 er2 er3 er4 er5", "pc-av.mad");
        front.dir("Locale").add("festrings hud", ".loc");
        Item art = front.dir("Art");
        for (String name : "7b 8b 10b 11b 14b 17b 20b 24b C11b C11m C12b 45b".split(" ")) {
            art.text("Univers" + name + ".ffn", "x");
        }
        Item layouts = front.dir("Layouts");
        layouts.add("carsetupdesc factdone factfirst factwelcome levelvictory missionbrief "
                    + "partsdesc teamprofile tournament", ".lay");
        Item dash = data.dir("DashHud");
        dash.add("UniversC12b unviers9b unviers9bi", ".ffn");
        dash.text("hud.loc", "x");
        Item tracks = data.dir("Track");
        tracks.add("alps autobahn canyon castle coastal farmland foothills forest industrial "
                   + "monaco1 monaco2 monaco3 monaco4 monaco5 skidpad extra", ".fsh");
        tracks.dir("Sky").text("coastal.fsh", "x");
        root.dir("SaveData").text("ignore", "x");
        Item old = root.dir("texpack");
        old.text("unused.png", "x");
        Item local = root.dir("texpack-local");
        local.add("a b c", ".png");
        local.text("note.txt", "x");
        local.dir("nested").text("ignore.png", "x");

        Inspector.Report all = Inspector.inspect(root);
        expect(all.basics == 4 && all.tracks == 15 && all.movies == 4, "complete inventory");
        expect(all.tables == 3 && all.layouts == 9 && all.fonts == 15, "language inventory");
        expect(all.pages == 3 && old.pageChecks == 0 && local.pageChecks == 1, "local pages only");
        expect(install.closes == 0 && movies.child("er1pc-av.mad").closes == 0, "unexpected asset reads");
        expect(exe.closes == 1 && label.closes == 1, "stream lifetime");
        expect(all.version.equals("unknown") && all.label.equals("3.5") && !all.conflict, "label only");

        movies.text("er2pc-av.mad", "");
        movies.dir("er4pc-av.mad");
        tracks.text("coastal.fsh", "");
        tracks.text("coastal.fsh.orig", "x");
        layouts.text("partsdesc.lay", "");
        dash.dir("hud.loc");
        dash.text("unviers9b.ffn", "");
        dash.text("univers9b.ffn", "x");
        Inspector.Report partial = Inspector.inspect(root);
        expect(partial.basics == 4 && partial.movies == 2 && partial.tracks == 14, "partial inventory");
        expect(partial.tables == 2 && partial.layouts == 8 && partial.fonts == 14, "partial language files");
    }

    private static byte[] decode(String key) {
        byte[] digest = new byte[key.length() / 2];
        for (int i = 0; i < digest.length; i++) {
            digest[i] = (byte) Integer.parseInt(key.substring(2 * i, 2 * i + 2), 16);
        }
        return digest;
    }

    private static void fingerprints() {
        byte[] a = decode("493e8b07acba0dc5486b10fe201418b50fb68425ecfe0189ea8cb315cbae2d96");
        byte[] b = decode("d1e6e662e3bd2c12929c0eec8f74dbb5c2447988afd2ab083b9f8eab6b29ab8e");
        Inspector.Report r = new Inspector.Report();
        r.identify("3.0", a);
        expect(r.version.equals("3.0") && !r.conflict, "3.0");
        r.identify("3.0", b);
        expect(r.version.equals("3.5") && r.label.equals("3.0") && r.conflict, "conflicting 3.5");
        r.identify("unknown", b);
        expect(r.version.equals("3.5") && !r.conflict, "no label");
        b[b.length - 1] ^= 1;
        r.identify("3.5", b);
        expect(r.version.equals("unknown") && !r.conflict, "last byte matters");
    }

    private static void boundedReads() throws IOException {
        Item root = new Item();
        for (int length : new int[] {SIZE - 1, SIZE, SIZE + 1, SIZE + 32768}) {
            Item exe = root.put("Porsche.exe", new byte[length]);
            Item tag = root.put("version.txt", new byte[4096]);
            Inspector.Report r = Inspector.inspect(root);
            expect(r.version.equals("unknown") && r.label.equals("unknown"), "unmatched content");
            expect(exe.reads == Math.min(length, SIZE + 1) && exe.closes == 1, "executable bound");
            expect(tag.reads <= 64 && tag.closes == 1, "version label bound");
        }
        Item exe = root.text("Porsche.exe", "x");
        exe.stalled = true;
        reject(root);
        expect(exe.closes == 1, "failed stream closed");
        exe.stalled = false;
        exe.denied = true;
        reject(root);
        exe.denied = false;
        root.text("version.txt", "3.5 beta");
        expect(Inspector.inspect(root).label.equals("unknown"), "invalid label");
        root.text("version.txt", "3.0\n");
        expect(Inspector.inspect(root).label.equals("3.0"), "short reads");
    }

    private static void launchInputs() {
        for (String invalid : new String[]{null, "", "-1", "0", "00", " 6", "03", "1e3", "2.5",
                "2147483648", "98765432100", "4\\n", "abc", "4;5", "１２"}) {
            expect(Inspector.id(invalid) == 0, "bad game ID");
        }
        expect(Inspector.id("1") == 1 && Inspector.id("2147483647") == Integer.MAX_VALUE, "valid ID");
        Item root = new Item();
        expect(Inspector.gameMetadata(root) == null, "no metadata");
        Item huge = root.put(".gamenative", new byte[19000]);
        expect(Inspector.gameMetadata(root) == null && huge.reads == 16385 && huge.closes == 1, "bounded");
        Item id = root.text(".gamenative", "42");
        expect("42".equals(Inspector.gameMetadata(root)) && id.closes == 1, "legacy ID");
        id.denied = true;
        expect(Inspector.gameMetadata(root) == null, "unreadable optional file");
        root.dir(".gamenative");
        expect(Inspector.gameMetadata(root) == null, "folder instead of file");
    }

    public static void main(String[] args) throws IOException {
        wrongTypesAndEmptyData();
        inventory();
        fingerprints();
        boundedReads();
        launchInputs();
        System.out.println("Inspector tests passed");
    }
}
