class Record
  def initialize(options)
    options.each { |k, v| eval("@#{k}=#{v.inspect}") }
  end
end
