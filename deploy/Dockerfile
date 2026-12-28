# ElixirFM: Haskell executable + Perl library + web interface.
# Build from the top directory:  docker build -f deploy/Dockerfile -t ghcr.io/otakar-smrz/elixir-fm .
#
# Dependencies come from the Ubuntu LTS archive, from Haskell/wl-pprint, and from the commit of
# encode-arabic named in Haskell/ElixirFM/cabal.project. Nothing is fetched from Hackage or CPAN.

# keep in step with Haskell/ElixirFM/cabal.project
ARG ENCODE_ARABIC=4887dc07ad51c6f9d133c8571c5616192616ea70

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
 || { echo "ENCODE_ARABIC and cabal.project name different commits"; exit 1; }
RUN printf 'packages: . ../wl-pprint /encode/Haskell/Encode\nshared: False\nexecutable-dynamic: False\n' > cabal.project \
 && cabal build --ghc-options=-j4 exe:elixir-fm exe:encode-arabic exe:encode exe:decode \
 && for x in elixir-fm encode-arabic encode decode; do cp "$(cabal list-bin exe:$x)" /out/; done \
 && strip /out/* \
 && ln -s elixir-fm /out/elixir

FROM ubuntu:24.04 AS runtime
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        apache2 libapache2-mod-fcgid curl libgmp10 \
        libcgi-pm-perl libcgi-fast-perl libcgi-application-perl \
        libfile-which-perl libjson-perl libxml-parser-perl \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /out/ /usr/local/bin/
COPY --from=build /encode/Perl/Encode/lib/ /usr/local/share/perl/site/
COPY Perl/ElixirFM/lib/ /usr/local/share/perl/site/
COPY Perl/ElixirFM/bin/ /usr/local/bin/
ENV PERL5LIB=/usr/local/share/perl/site LANG=C.UTF-8
RUN sed -i '1s,^#! *perl,#!/usr/bin/perl,' /usr/local/bin/*.pl && chmod 755 /usr/local/bin/*.pl \
 && rm /usr/local/bin/elixir-wx.pl \
 && perl /usr/local/share/perl/site/ElixirFM/Data/Compose.PL
COPY Perl/ElixirFM/cgi/elixir/index.fcgi deploy/elixir /srv/cgi-bin/elixir/
COPY Perl/ElixirFM/cgi/elixir/index.html Perl/ElixirFM/css/ elixir-fm.png /srv/www/elixir/
RUN mv /srv/www/elixir/elixir-fm.png /srv/www/elixir/elixir.png \
 && chmod 755 /srv/cgi-bin/elixir/*
COPY deploy/apache.conf /etc/apache2/elixir.conf

# The build fails here if any published example is not reproduced
FROM runtime AS test
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3
COPY Perl/ElixirFM/t /t/t
COPY tests README.ipynb /t/
COPY Perl/ElixirFM/README.ipynb /t/Perl.ipynb
RUN cd /t && prove -r t && python3 notebook.py README.ipynb Perl.ipynb && touch /passed

FROM runtime
COPY --from=test /passed /etc/elixir-tests-passed
USER www-data
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s \
    CMD curl -fsS "http://127.0.0.1:8080/cgi-bin/elixir/index.fcgi?mode=home" -o /dev/null || exit 1
STOPSIGNAL SIGWINCH
CMD ["apache2", "-f", "/etc/apache2/elixir.conf", "-DFOREGROUND"]
