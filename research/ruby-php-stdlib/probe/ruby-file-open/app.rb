require "net/http"

def read_config(path)
  f = File.open(path)
  f.read
end

def fetch(uri)
  Net::HTTP.get(uri)
end
