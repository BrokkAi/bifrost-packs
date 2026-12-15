package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Path;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class GuardedCopy {
    public void checkedThenCopied(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = checkDestinationForTraversal(destination, new File(destination, entry.getName()));
        copy(zip, file);
    }

    public void checkedByWrapper(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = makeDestinationFile(destination, entry.getName());
        copy(zip, file);
    }

    public void validatedInPlace(ZipInputStream zip, File destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination, entry.getName());
        validateExtractPath(destination, file);
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }

    static void validateExtractPath(File destination, File file) throws IOException {
        Path root = destination.toPath().normalize().toAbsolutePath();
        if (!file.toPath().normalize().toAbsolutePath().startsWith(root)) {
            throw new IOException("Bad zip entry: " + file);
        }
    }

    static File makeDestinationFile(File destination, String name) throws IOException {
        return checkDestinationForTraversal(destination, new File(destination, name));
    }

    static File checkDestinationForTraversal(File destination, File file) throws IOException {
        if (!file.getCanonicalPath().startsWith(destination.getCanonicalPath() + File.separator)) {
            throw new IOException("Bad zip entry: " + file);
        }
        return file;
    }

    static void copy(InputStream in, File file) throws IOException {
        try (FileOutputStream out = new FileOutputStream(file)) {
            in.transferTo(out);
        }
    }
}
