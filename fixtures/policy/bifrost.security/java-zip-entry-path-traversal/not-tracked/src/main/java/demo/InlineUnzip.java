package demo;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class InlineUnzip {
    public void concatenatedInline(ZipInputStream zip, String destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        try (FileOutputStream out = new FileOutputStream(destination + File.separator + entry.getName())) {
            zip.transferTo(out);
        }
    }

    public void concatenatedFile(ZipInputStream zip, String destination) throws IOException {
        ZipEntry entry = zip.getNextEntry();
        File file = new File(destination + File.separator + entry.getName());
        try (FileOutputStream out = new FileOutputStream(file)) {
            zip.transferTo(out);
        }
    }
}
