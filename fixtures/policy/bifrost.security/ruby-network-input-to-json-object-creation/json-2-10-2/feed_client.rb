require "json"
require "net/http"

# Positives: a network response reaches a json call that creates objects.
module FeedClient
  def self.load_feed(uri)
    body = Net::HTTP.get(uri)
    JSON.load(body)
  end

  def self.restore_feed(uri)
    JSON.restore(Net::HTTP.get(uri))
  end

  def self.unsafe_load_feed(uri)
    JSON.unsafe_load(Net::HTTP.get(uri))
  end

  def self.parse_with_additions(uri)
    body = Net::HTTP.get(uri)
    JSON.parse(body, create_additions: true)
  end

  def self.parse_bang_with_additions(uri)
    JSON.parse!(Net::HTTP.get(uri), symbolize_names: false, create_additions: true)
  end

  def self.load_with_proc(uri)
    JSON.load(Net::HTTP.get(uri), nil, allow_nan: true)
  end
end

# Near misses: no object creation, or not network input.
module SafeFeedClient
  def self.parse_plain(uri)
    JSON.parse(Net::HTTP.get(uri))
  end

  def self.parse_without_additions(uri)
    JSON.parse(Net::HTTP.get(uri), create_additions: false)
  end

  def self.load_without_additions(uri)
    JSON.load(Net::HTTP.get(uri), nil, create_additions: false)
  end

  def self.load_local_config
    JSON.load(File.read("config.json"))
  end
end
