package org.nfs5tools.datacheck;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

/** Read-only checks on named children of a caller-selected directory. */
final class Inspector {
    private static final String UNKNOWN = "unknown";
    private static final int SAMPLE_BYTES = 2129965;
    private static final String PC30 =
            "493e8b07acba0dc5486b10fe201418b50fb68425ecfe0189ea8cb315cbae2d96";
    private static final String PC35 =
            "d1e6e662e3bd2c12929c0eec8f74dbb5c2447988afd2ab083b9f8eab6b29ab8e";
    private static final String[] TRACKS = {
        "alps", "autobahn", "canyon", "castle", "coastal", "farmland", "foothills",
        "forest", "industrial", "monaco1", "monaco2", "monaco3", "monaco4", "monaco5", "skidpad"
    };
    private static final String[] FONT_NAMES = {
        "Univers7b", "Univers8b", "Univers10b", "Univers11b", "Univers14b", "Univers17b",
        "Univers20b", "Univers24b", "UniversC11b", "UniversC11m", "UniversC12b", "Univers45b"
    };
    private static final String[] HUD_FONTS = {"UniversC12b", "unviers9b", "unviers9bi"};
    private static final String[] LAYOUTS = {
        "carsetupdesc", "factdone", "factfirst", "factwelcome", "levelvictory",
        "missionbrief", "partsdesc", "teamprofile", "tournament"
    };

    private Inspector() {}

    interface Node {
        Node child(String name) throws IOException;
        boolean directory();
        boolean nonEmpty() throws IOException;
        InputStream open() throws IOException;
        int countPages() throws IOException;
    }

    static final class Report {
        int basics;
        String version = UNKNOWN;
        String label = UNKNOWN;
        boolean conflict;
        int movies;
        int tracks;
        int pages;
        int tables;
        int fonts;
        int layouts;

        // A label alone never establishes the executable version.
        void identify(String tag, byte[] digest) {
            label = tag;
            String key = digest == null ? "" : hex(digest);
            version = PC30.equals(key) ? "3.0" : PC35.equals(key) ? "3.5" : UNKNOWN;
            conflict = !UNKNOWN.equals(version) && !UNKNOWN.equals(label) && !version.equals(label);
        }
    }

    static int id(String value) {
        if (value == null || value.length() > 10 || !value.matches("[1-9][0-9]*")) return 0;
        try { return Integer.parseInt(value); }
        catch (NumberFormatException tooLarge) { return 0; }
    }

    static String gameMetadata(Node root) {
        // Optional. Do not block a directory inspection on private or malformed metadata.
        try {
            Node item = file(root, ".gamenative");
            if (item == null) return null;
            byte[] block = new byte[16385];
            int used = 0;
            try (InputStream stream = item.open()) {
                while (used < block.length) {
                    int n = stream.read(block, used, block.length - used);
                    if (n < 0) return new String(block, 0, used, StandardCharsets.UTF_8);
                    if (n == 0) return null;
                    used += n;
                }
            }
        } catch (IOException | RuntimeException ignored) {
            return null;
        }
        return null;
    }

    static Report inspect(Node root) throws IOException {
        if (root == null || !root.directory()) throw new IOException("Select a folder");
        Report report = new Report();
        Node exe = file(root, "Porsche.exe");
        Node front = directory(root, "FEData");
        Node data = directory(root, "GameData");
        if (exe != null) report.basics++;
        if (file(root, "install.txt") != null) report.basics++;
        if (front != null && front.nonEmpty()) report.basics++;
        if (data != null && data.nonEmpty()) report.basics++;
        report.identify(readLabel(file(root, "version.txt")), fingerprint(exe));

        Node movies = directory(front, "Movies");
        for (int i = 1; i <= 4; i++) {
            if (file(movies, "er" + i + "pc-av.mad") != null) report.movies++;
        }
        Node locale = directory(front, "Locale");
        Node dash = directory(data, "DashHud");
        if (file(locale, "festrings.loc") != null) report.tables++;
        if (file(locale, "hud.loc") != null) report.tables++;
        if (file(dash, "hud.loc") != null) report.tables++;
        report.fonts = count(directory(front, "Art"), FONT_NAMES, ".ffn")
                + count(dash, HUD_FONTS, ".ffn");
        report.layouts = count(directory(front, "Layouts"), LAYOUTS, ".lay");
        report.tracks = count(directory(data, "Track"), TRACKS, ".fsh");
        Node pack = directory(root, "texpack-local");
        if (pack != null) report.pages = pack.countPages();
        return report;
    }

    private static Node directory(Node parent, String name) throws IOException {
        Node child = parent == null ? null : parent.child(name);
        return child != null && child.directory() ? child : null;
    }

    private static Node file(Node parent, String name) throws IOException {
        Node child = parent == null ? null : parent.child(name);
        return child != null && !child.directory() && child.nonEmpty() ? child : null;
    }

    private static int count(Node parent, String[] names, String suffix) throws IOException {
        int result = 0;
        for (String name : names) {
            if (file(parent, name + suffix) != null) result++;
        }
        return result;
    }

    private static String readLabel(Node marker) throws IOException {
        if (marker == null) return UNKNOWN;
        byte[] bytes = new byte[64];
        int used = 0;
        try (InputStream in = marker.open()) {
            if (in == null) throw new IOException("Cannot read version label");
            while (used < bytes.length) {
                int n = in.read(bytes, used, bytes.length - used);
                if (n < 0) break;
                if (n == 0) throw new IOException("Incomplete version label");
                used += n;
            }
        }
        String tag = new String(bytes, 0, used, StandardCharsets.US_ASCII).trim();
        return "3.0".equals(tag) || "3.5".equals(tag) ? tag : UNKNOWN;
    }

    private static byte[] fingerprint(Node exe) throws IOException {
        if (exe == null) return null;
        MessageDigest digest;
        try {
            digest = MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException missing) {
            throw new IOException("SHA-256 unavailable", missing);
        }
        // Some document providers do not report a size. Reject a matching
        // prefix with an extra byte without reading the rest of a large file.
        byte[] buffer = new byte[16384];
        int left = SAMPLE_BYTES;
        try (InputStream in = exe.open()) {
            if (in == null) throw new IOException("Cannot read executable");
            while (left > 0) {
                int n = in.read(buffer, 0, Math.min(left, buffer.length));
                if (n < 0) return null;
                if (n == 0) throw new IOException("Incomplete executable");
                digest.update(buffer, 0, n);
                left -= n;
            }
            if (in.read() != -1) return null;
        }
        return digest.digest();
    }

    private static String hex(byte[] bytes) {
        String digits = "0123456789abcdef";
        StringBuilder result = new StringBuilder(2 * bytes.length);
        for (byte b : bytes) {
            result.append(digits.charAt((b & 255) >>> 4));
            result.append(digits.charAt(b & 15));
        }
        return result.toString();
    }
}
