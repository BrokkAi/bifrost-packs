const fs = require( 'fs' );

const covered = [];
eval( fs.readFileSync( './examples/files.js' ).toString() );
for ( var key in files ) covered.push( key );
