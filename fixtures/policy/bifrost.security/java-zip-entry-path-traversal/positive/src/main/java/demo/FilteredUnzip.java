package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.FileWriter;
import java.io.IOException;
import java.nio.charset.Charset;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class FilteredUnzip {
    public void skipsMetadata(ZipInputStream zip, Path root) throws IOException {
        ZipEntry entry;
        while ((entry = zip.getNextEntry()) != null) {
            String name = entry.getName();
            if (name.startsWith("META-INF")) {
                continue;
            }
            Path target = root.resolve(name).normalize();
            Files.copy(zip, target);
        }
    }

    public void textOnly(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry;
        while ((entry = zip.getNextEntry()) != null) {
            if (!entry.getName().contains(".txt")) {
                continue;
            }
            File file = new File(destination, entry.getName());
            try (FileOutputStream out = new FileOutputStream(file)) {
                zip.transferTo(out);
            }
        }
    }

    public void canonicalString(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        String path = new File(destination, entry.getName()).getCanonicalPath();
        try (FileOutputStream out = new FileOutputStream(path)) {
            zip.transferTo(out);
        }
    }

    public void writers(ZipInputStream zip, File destination, Charset charset) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        try (FileWriter writer = new FileWriter(file, charset, false)) {
            writer.write("x");
        }
        Files.writeString(file.toPath(), "x", charset);
        try (var writer = Files.newBufferedWriter(file.toPath(), charset)) {
            writer.write("x");
        }
    }
}
