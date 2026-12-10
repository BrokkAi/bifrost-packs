require "json"
require "net/http"

class FlagReader
  def flagged(uri)
    flag = Net::HTTP.get(uri)
    JSON.parse("{}", allow_control_characters: flag)
  end
end
