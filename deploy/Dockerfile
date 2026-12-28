# ElixirFM: Haskell executable + Perl library + web interface.
# Build from the top directory:  docker build -f deploy/Dockerfile -t ghcr.io/otakar-smrz/elixir-fm .
#
# Dependencies come from the Ubuntu LTS archive, from Haskell/wl-pprint, and from the release of
# encode-arabic named in Haskell/ElixirFM/cabal.project. Nothing is fetched from Hackage or CPAN.

# keep in step with Haskell/ElixirFM/cabal.project
ARG ENCODE_ARABIC=v1.4.0

FROM scratch AS encode-arabic
ARG ENCODE_ARABIC
ADD https://github.com/otakar-smrz/encode-arabic.git#${ENCODE_ARABIC} /

FROM ubuntu:24.04 AS build
ARG ENCODE_ARABIC
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        ghc cabal-install libghc-mtl-dev libghc-optparse-applicative-dev
ENV CABAL_CONFIG=/etc/cabal-none
RUN touch /etc/cabal-none && mkdir /out
COPY --from=encode-arabic / /encode
COPY Haskell /src/Haskell
WORKDIR /src/Haskell/ElixirFM
RUN grep -q "tag: *$ENCODE_ARABIC\$" cabal.project \
 || { echo "ENCODE_ARABIC and cabal.project name different versions"; exit 1; }
RUN printf 'packages: . ../wl-pprint /encode/Haskell/Encode\nshared: False\nexecutable-dynamic: False\n' > cabal.project \
 && cabal build --ghc-options=-j4 exe:elixir-fm exe:encode-arabic exe:encode exe:decode \
 && for x in elixir-fm encode-arabic encode decode; do cp "$(cabal list-bin exe:$x)" /out/; done \
 && strip /out/* \
 && ln -s elixir-fm /out/elixir

FROM node:24-slim AS nodejs
WORKDIR /nodejs
COPY Nodejs/package.json Nodejs/package-lock.json Nodejs/tsconfig.json ./
RUN npm ci --ignore-scripts
COPY Nodejs/src src
RUN npm run check && npm prune --omit=dev --ignore-scripts

FROM ubuntu:24.04 AS runtime
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        apache2 libapache2-mod-fcgid curl libgmp10 \
        libcgi-pm-perl libcgi-fast-perl libcgi-application-perl \
        libfile-which-perl libjson-perl libxml-parser-perl \
        python3-fastapi python3-uvicorn \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /out/ /usr/local/bin/
COPY --from=build /encode/Perl/Encode/lib/ /usr/local/share/perl/site/
COPY Perl/ElixirFM/lib/ /usr/local/share/perl/site/
COPY Perl/ElixirFM/bin/ /usr/local/bin/
COPY Python/ElixirFM/ElixirFM/ /usr/local/share/python/site/ElixirFM/
COPY --from=nodejs /usr/local/bin/node /usr/local/bin/
COPY --from=nodejs /nodejs /usr/local/share/nodejs
ENV PERL5LIB=/usr/local/share/perl/site PYTHONPATH=/usr/local/share/python/site PYTHONDONTWRITEBYTECODE=1 LANG=C.UTF-8
RUN sed -i '1s,^#! *perl,#!/usr/bin/perl,' /usr/local/bin/*.pl && chmod 755 /usr/local/bin/*.pl \
 && rm /usr/local/bin/elixir-wx.pl \
 && perl /usr/local/share/perl/site/ElixirFM/Data/Compose.PL
COPY Perl/ElixirFM/cgi/elixir/index.fcgi Perl/ElixirFM/cgi/elixir/api.fcgi deploy/elixir /srv/cgi-bin/elixir/
COPY Perl/ElixirFM/cgi/elixir/index.html Perl/ElixirFM/css/ elixir-fm.png /srv/www/elixir/
RUN mv /srv/www/elixir/elixir-fm.png /srv/www/elixir/elixir.png \
 && chmod 755 /srv/cgi-bin/elixir/*
COPY deploy/apache.conf /etc/apache2/elixir.conf

# The build fails here if any published example is not reproduced
FROM runtime AS test
COPY Perl/ElixirFM/t /t/t
COPY tests README.ipynb /t/
COPY Perl/ElixirFM/README.ipynb /t/Perl.ipynb
RUN cd /t && prove -r t && python3 notebook.py README.ipynb Perl.ipynb && sh api.sh && touch /passed

FROM runtime
COPY --from=test /passed /etc/elixir-tests-passed
USER www-data
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s \
    CMD curl -fsS "http://127.0.0.1:8080/cgi-bin/elixir/index.fcgi?mode=home" -o /dev/null || exit 1
STOPSIGNAL SIGWINCH
CMD ["apache2", "-f", "/etc/apache2/elixir.conf", "-DFOREGROUND"]
