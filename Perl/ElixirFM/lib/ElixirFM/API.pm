# ##################################################################################################
#
# ElixirFM REST API, see API.md ####################################################################

package ElixirFM::API;

use strict;

our $VERSION = '1.3.0';


use ElixirFM;

use ElixirFM::Exec './elixir';

use Encode;

use JSON;


our $json = JSON->new()->utf8()->canonical()->allow_nonref();

our %routes = ( 'resolve'   =>  'Analyze the words of the text',
                'inflect'   =>  'Inflect the entries of the lexicon',
                'derive'    =>  'Derive other words from the entries',
                'lookup'    =>  'Look up the words in the lexicon',
                'merge'     =>  'Merge templates with roots',
                'root'      =>  'List the roots of the words found by lookup' );

our %depth = ( 'resolve' => 2, 'inflect' => 2, 'derive' => 2, 'lookup' => 4, 'merge' => 1 );


# answers one request, given as a CGI object

sub main {

    my $q = $_[0];

    my ($status, $data) = eval { respond($q) };

    ($status, $data) = failure(500, 'ElixirFM has failed') if $@;

    warn $@ if $@;

    binmode STDOUT;

    print $q->header(-type => 'application/json', -charset => 'utf-8', -status => $status), $json->encode($data);
}


sub respond {

    my $q = $_[0];

    my ($route) = $q->path_info() =~ m{^/api/v1(?:/([a-z]*))?$} or return failure(404, 'Not Found');

    return failure(404, 'Not Found') if $route and not exists $routes{$route};

    return failure(405, 'Method Not Allowed') unless $q->request_method() =~ /^(?:GET|HEAD)$/;

    return (200, { 'api/v1' => { map { $_ => { 'desc' => $routes{$_}, 'routes' => { 'GET' => "/api/v1/$_?text=" } } }
                                     keys %routes } }) unless $route;

    my $text = decode 'UTF-8', scalar $q->param('text') // '';

    return failure(400, 'Query parameter text is required') unless $text =~ /\S/;

    return failure(400, 'Characters above U+FFFF, such as emoji, are not supported') if $text =~ /[^\x{0}-\x{FFFF}]/;

    my $result = $route eq 'root' ? roots(elixir('lookup', $text)) : elixir($route, $text);

    return (200, { 'status' => 200, 'result' => $result });
}


sub failure {

    my ($status, $reason) = @_;

    return $status, { 'status' => $status, 'reason' => $reason };
}


sub elixir {

    my ($mode, $text) = @_;

    my $data = ElixirFM::Exec::elixir($mode, [], $text);

    die "elixir $mode: exit status $?" if $?;

    # like ElixirFM::unpretty, but a text can start with any character

    return [ map {

                my @rows = map { [ split /\t/, $_, -1 ] } map { split /\n/, $_ } ElixirFM::unwords($_, '');

                [ map { nodes($_, $depth{$mode}) } @{ElixirFM::groups(grep { join('', @{$_}) =~ /\S/ } @rows)} ]

             } ElixirFM::unlines($data, '') ];
}


# below the given depth, the tree does not branch and becomes a list of values

sub nodes {

    my ($tree, $depth) = @_;

    my ($node, @data) = @{$tree};

    return [ $node, @data ? map { nodes($_, $depth - 1) } @data : [] ] if $depth > 0;

    my @list = $node;

    push @list, $data[0][0] and @data = @{$data[0]}[1 .. @{$data[0]} - 1] while @data;

    return [ @list ];
}


sub roots {

    my %seen;

    return [ grep { not $seen{$_} ++ }

             map { JSON->new()->allow_nonref()->decode($_->[1]) }        # form, root, ...

             map { @{$_}[1 .. @{$_} - 1] }  # forms of the tags
             map { @{$_}[1 .. @{$_} - 1] }  # tags of the entries
             map { @{$_}[1 .. @{$_} - 1] }  # entries of the nests
             map { @{$_}[1 .. @{$_} - 1] }  # nests of the words
             map { @{$_} } @{$_[0]} ];
}


1;
