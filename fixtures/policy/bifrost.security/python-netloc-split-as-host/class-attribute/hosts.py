from urllib.parse import urlparse


class Client:
    def __init__(self, url):
        self.parsed = urlparse(url)

    def host(self):
        return self.parsed.netloc.split(":")[0]
