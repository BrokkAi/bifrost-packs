from urllib.parse import urlparse

from yarl import URL


def yarl_authority(url):
    return URL(url).authority.split(":")[0]


class Endpoint:
    netloc = "service:a"


def unrelated_netloc(endpoint: Endpoint):
    return endpoint.netloc.split(":")[0]


def netloc_parameter(netloc):
    host, _, port = netloc.partition(":")
    return host, port


def yarl_raw_authority(url):
    return URL(url).raw_authority.rsplit(":", 1)[0]


def parameter_next_to_urlparse(url, netloc):
    scheme = urlparse(url).scheme
    return scheme, netloc.split(":")[0]


class AddressBook:
    def urlparse(self, entry):
        return Endpoint()


def same_named_parser(book: AddressBook, entry):
    return book.urlparse(entry).netloc.split(":")[0]
