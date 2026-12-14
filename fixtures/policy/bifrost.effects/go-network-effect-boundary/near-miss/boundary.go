// No selected function below touches the network. They use the same packages and
// the same net.Conn and net.Listener values as the finding case, but only read
// local state, parse text or wrap a reader without reading from it.
package app

import (
	"encoding/gob"
	"io"
	"net"
	"net/http"
	"net/url"
	"time"
)

func peer(conn net.Conn) net.Addr {
	return conn.RemoteAddr()
}

func local(conn net.Conn) net.Addr {
	return conn.LocalAddr()
}

func boundAddress(listener net.Listener) net.Addr {
	return listener.Addr()
}

func limitTime(conn net.Conn, deadline time.Time) error {
	return conn.SetDeadline(deadline)
}

func parse(text string) (*url.URL, error) {
	return url.Parse(text)
}

func wrap(conn net.Conn) io.Reader {
	return io.LimitReader(conn, 1024)
}

func decoder(conn net.Conn) *gob.Decoder {
	return gob.NewDecoder(conn)
}

func register(handler http.Handler) {
	http.Handle("/", handler)
}

// uncalledDial reaches the network, but it is not selected and no selected
// function calls it.
func uncalledDial() (net.Conn, error) {
	return net.Dial("tcp", "api.example.com:80")
}
