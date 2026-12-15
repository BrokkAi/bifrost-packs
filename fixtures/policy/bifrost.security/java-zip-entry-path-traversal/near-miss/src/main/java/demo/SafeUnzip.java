package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class SafeUnzip {
    public void normalizedPath(ZipInputStream zip, Path root) throws IOException {
        Path base = root.normalize();
        ZipEntry entry;
        while ((entry = zip.getNextEntry()) != null) {
            Path target = base.resolve(entry.getName()).normalize();
            if (!target.startsWith(base)) {
                throw new IOException("Bad zip entry: " + entry.getName());
            }
            Files.copy(zip, target);
        }
    }

    public void canonicalPath(ZipInputStream zip, File destination) throws IOException {
        String base = destination.getCanonicalPath() + File.separator;
        ZipEntry entry;
        while ((entry = zip.getNextEntry()) != null) {
            File file = new File(destination, entry.getName());
            if (!file.getCanonicalPath().startsWith(base)) {
                throw new IOException("Bad zip entry: " + entry.getName());
            }
            try (FileOutputStream out = new FileOutputStream(file)) {
                zip.transferTo(out);
            }
        }
    }

    public void windowsSeparator(ZipInputStream zip, File destination) throws IOException {
        String base = destination.getCanonicalPath() + "\\";
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        if (!file.getCanonicalPath().startsWith(base)) {
            throw new IOException("Bad zip entry: " + entry.getName());
        }
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void canonicalPaths(ZipInputStream zip, File destination) throws IOException {
        Path base = destination.getCanonicalFile().toPath();
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        if (!file.getCanonicalFile().toPath().startsWith(base)) {
            throw new IOException("Bad zip entry: " + entry.getName());
        }
        Files.copy(zip, file.toPath());
    }

    public void checkedByHelper(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        ensureInside(destination, file);
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void nameOnlyLogged(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        System.out.println("extracting " + entry.getName());
        File file = new File(destination, "payload.bin");
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void flatName(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        String name = new File(entry.getName()).getName();
        File file = new File(destination, name);
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void lookalike(Manifest manifest, File destination) throws IOException {
        File file = new File(destination, manifest.getName());
        try (FileOutputStream out = new FileOutputStream(file)) {
            out.write(1);
        }
    }

    private static void ensureInside(File destination, File file) throws IOException {
        if (!file.getCanonicalPath().startsWith(destination.getCanonicalPath() + File.separator)) {
            throw new IOException("Bad zip entry: " + file);
        }
    }

    static final class Manifest {
        String getName() {
            return "manifest.txt";
        }
    }
}
