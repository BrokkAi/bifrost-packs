package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class CopyHelper {
    public void uncheckedThenCopied(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry;
        while ((entry = zip.getNextEntry()) != null) {
            copy(zip, new File(destination, entry.getName()));
        }
    }

    public void parentDirOnly(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        ensureParentDir(file);
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void entryTypeChecked(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        validateEntry(entry);
        File file = new File(destination, entry.getName());
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    static void validateEntry(ZipEntry entry) throws IOException {
        if (entry.getSize() > 10_000_000L) {
            throw new IOException("Entry too large: " + entry.getName());
        }
    }

    static void ensureParentDir(File file) throws IOException {
        File parent = file.getParentFile();
        if (!parent.isDirectory() && !parent.mkdirs()) {
            throw new IOException("Cannot create " + parent);
        }
    }

    static void copy(InputStream in, File file) throws IOException {
        try (FileOutputStream out = new FileOutputStream(file)) {
            in.transferTo(out);
        }
    }
}
