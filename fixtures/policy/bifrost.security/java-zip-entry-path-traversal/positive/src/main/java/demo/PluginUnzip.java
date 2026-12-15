package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Enumeration;
import java.util.jar.JarEntry;
import java.util.jar.JarInputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import java.util.zip.ZipInputStream;

public class PluginUnzip {
    public void extract(InputStream archive, File destination) throws IOException {
        try (ZipInputStream zip = new ZipInputStream(archive)) {
            ZipEntry entry;
            while ((entry = zip.getNextEntry()) != null) {
                File file = new File(destination, entry.getName());
                if (entry.isDirectory()) {
                    file.mkdirs();
                    continue;
                }
                try (FileOutputStream out = new FileOutputStream(file)) {
                    zip.transferTo(out);
                }
            }
        }
    }

    public void extractFile(ZipFile zip, Path root) throws IOException {
        Enumeration<? extends ZipEntry> entries = zip.entries();
        while (entries.hasMoreElements()) {
            ZipEntry entry = entries.nextElement();
            Path target = root.resolve(entry.getName());
            Files.copy(zip.getInputStream(entry), target);
        }
    }

    public void normalizedOnly(ZipInputStream zip, Path root) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        Path target = root.resolve(entry.getName()).normalize();
        try (var out = Files.newOutputStream(target)) {
            zip.transferTo(out);
        }
    }

    public void concatenated(ZipInputStream zip, String destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        String path = destination + File.separator + entry.getName();
        try (FileOutputStream out = new FileOutputStream(path)) {
            zip.transferTo(out);
        }
    }

    public void concatenatedInline(ZipInputStream zip, String destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        try (FileOutputStream out = new FileOutputStream(destination + "/" + entry.getName())) {
            zip.transferTo(out);
        }
    }

    public void jar(JarInputStream jar, String destination) throws IOException {
        JarEntry entry = jar.getNextJarEntry();
        Files.write(Paths.get(destination, entry.getName()), jar.readAllBytes());
    }

    public void unnormalizedCheck(ZipInputStream zip, Path root) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        Path target = root.resolve(entry.getName());
        if (!target.startsWith(root)) {
            throw new IOException("entry outside the target: " + entry.getName());
        }
        Files.copy(zip, target);
    }

    public void canonicalPrefixWithoutSeparator(ZipInputStream zip, File destination) throws IOException {
        Files.createDirectories(destination.toPath());
        String base = destination.getCanonicalPath();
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
}
