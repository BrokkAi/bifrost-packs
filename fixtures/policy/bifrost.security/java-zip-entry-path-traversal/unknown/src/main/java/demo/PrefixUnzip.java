package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class PrefixUnzip {
    public void checkedElsewhere(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        if (!isInside(destination, file)) {
            return;
        }
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    public void normalizedStringPrefix(ZipInputStream zip, Path root) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        Path target = root.resolve(entry.getName()).normalize();
        if (!target.toString().startsWith(root.toString())) {
            throw new IOException("Bad zip entry: " + entry.getName());
        }
        Files.copy(zip, target);
    }

    private static boolean isInside(File destination, File file) {
        return file.toPath().normalize().startsWith(destination.toPath().normalize());
    }
}
