class Settings:
    def get(self, key):
        return "value"


environ = Settings()


def app_environ():
    return environ.get("PORT").strip()


def getenv(key):
    return "value"


def app_getenv():
    return getenv("PORT").strip()
