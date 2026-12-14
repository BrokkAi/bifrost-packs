// Every selected function below opens or uses the network, so each one is a
// finding. Before bifrost.go.stdlib.net 3.2.0 and its companions declared the
// effect, all of them except fetch ended complete with no finding (#692).
package app

import (
	"compress/gzip"
	"io"
	"net"
	"net/http"
	"time"
)

func dial() (net.Conn, error) {
	return net.Dial("tcp", "api.example.com:80")
}

func dialTimeout(limit time.Duration) (net.Conn, error) {
	return net.DialTimeout("tcp", "api.example.com:80", limit)
}

func throughHelper() (net.Conn, error) {
	return dial()
}

func listen() (net.Listener, error) {
	return net.Listen("tcp", ":8080")
}

func accept(listener net.Listener) (net.Conn, error) {
	return listener.Accept()
}

func stopListening(listener net.Listener) error {
	return listener.Close()
}

func hangUp(conn net.Conn) error {
	return conn.Close()
}

func serve(listener net.Listener, handler http.Handler) error {
	return http.Serve(listener, handler)
}

func listenAndServe(handler http.Handler) error {
	return http.ListenAndServe(":8080", handler)
}

func readAll(conn net.Conn) ([]byte, error) {
	return io.ReadAll(conn)
}

func readGzipHeader(conn net.Conn) (*gzip.Reader, error) {
	return gzip.NewReader(conn)
}

func fetch() (*http.Response, error) {
	return http.Get("http://api.example.com/")
}
