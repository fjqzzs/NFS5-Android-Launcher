package org.nfs5tools.datacheck;

import android.content.ContentResolver;
import android.database.Cursor;
import android.net.Uri;
import android.os.CancellationSignal;
import android.provider.DocumentsContract;
import android.provider.DocumentsContract.Document;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** One transient document-tree grant. Never enumerates the whole volume. */
final class Tree implements Inspector.Node {
    private static final String[] FIELDS = {
        Document.COLUMN_DOCUMENT_ID, Document.COLUMN_DISPLAY_NAME,
        Document.COLUMN_MIME_TYPE, Document.COLUMN_SIZE
    };
    private final ContentResolver resolver;
    private final Uri tree;
    private final CancellationSignal cancel;
    private final String id;
    private final boolean folder;
    private final long length;
    private Map<String, Tree> cache;

    Tree(ContentResolver resolver, Uri tree, CancellationSignal cancel) {
        this(resolver, tree, cancel, DocumentsContract.getTreeDocumentId(tree), true, -1);
    }

    private Tree(ContentResolver resolver, Uri tree, CancellationSignal cancel,
                 String id, boolean folder, long length) {
        this.resolver = resolver;
        this.tree = tree;
        this.cancel = cancel;
        this.id = id;
        this.folder = folder;
        this.length = length;
    }

    private Map<String, Tree> entries() throws IOException {
        cancel.throwIfCanceled();
        if (cache != null) return cache;
        Map<String, Tree> found = new HashMap<>();
        if (!folder) return found;
        Uri children = DocumentsContract.buildChildDocumentsUriUsingTree(tree, id);
        try (Cursor c = resolver.query(children, FIELDS, null, null, null, cancel)) {
            if (c == null || c.getExtras().getBoolean(DocumentsContract.EXTRA_LOADING)) throw new IOException();
            while (c.moveToNext()) {
                cancel.throwIfCanceled();
                if (found.size() >= 20000 || c.isNull(0) || c.isNull(1)) throw new IOException();
                String name = c.getString(1).toLowerCase(Locale.ROOT);
                if (name.isEmpty() || name.length() > 1024 || found.containsKey(name)) throw new IOException();
                boolean dir = Document.MIME_TYPE_DIR.equals(c.getString(2));
                long size = c.isNull(3) ? -1L : c.getLong(3);
                found.put(name, new Tree(resolver, tree, cancel, c.getString(0), dir, size));
            }
        }
        cache = found;
        return cache;
    }

    @Override public Tree child(String name) throws IOException {
        return entries().get(name.toLowerCase(Locale.ROOT));
    }

    @Override public boolean directory() { return folder; }

    @Override public boolean nonEmpty() throws IOException {
        if (folder) return !entries().isEmpty();
        if (length >= 0) return length > 0;
        try (InputStream stream = open()) { return stream.read() >= 0; }
    }

    @Override public InputStream open() throws IOException {
        cancel.throwIfCanceled();
        if (folder) throw new IOException();
        InputStream stream = resolver.openInputStream(DocumentsContract.buildDocumentUriUsingTree(tree, id));
        if (stream == null) throw new IOException();
        return stream;
    }

    @Override public int countPages() throws IOException {
        int count = 0;
        for (Map.Entry<String, Tree> item : entries().entrySet()) {
            Tree file = item.getValue();
            if (!file.folder && item.getKey().endsWith(".png") && file.nonEmpty()) count++;
        }
        return count;
    }
}
