require "json"
require "net/http"

class FeedReader
  def lenient(uri)
    body = Net::HTTP.get(uri)
    JSON.parse(body, allow_control_characters: true)
  end

  def strict(uri)
    body = Net::HTTP.get(uri)
    JSON.parse(body, allow_control_characters: false)
  end

  def plain(uri)
    body = Net::HTTP.get(uri)
    JSON.parse(body)
  end
end
