source "https://rubygems.org"
ruby file: ".ruby-version"

gem "jekyll"
gem "csv" # no longer in base ruby
gem "faraday-retry"
# Cloudflare excludes development gems during install, but not during the build.
gem "bundler-audit", require: false
group :jekyll_plugins do
  gem "jekyll-remote-theme"
  gem "jekyll-paginate"
  gem "jekyll-sitemap"
  gem "jekyll-gist"
  gem "jekyll-feed"
  gem "jemoji"
  gem "jekyll-include-cache"
  gem "jekyll-redirect-from"
end
