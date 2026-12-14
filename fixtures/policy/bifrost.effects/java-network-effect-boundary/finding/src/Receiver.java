package app;

import java.io.IOException;
import java.io.InputStream;
import java.io.ObjectInputStream;

/** The constructor reads the stream header, and the stream can be a socket's. */
final class Receiver {
    ObjectInputStream open(InputStream socketStream) throws IOException {
        return new ObjectInputStream(socketStream);
    }
}
