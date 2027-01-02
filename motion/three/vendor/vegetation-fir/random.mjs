// MIT © 2026 Akihiro Oyamada; source: yomotsu/vegetation aade61cb2eec00aa8297df683ebe2cd10d085504
// Mechanical type-strip and relative .mjs import rewrite; LICENSE in vendor_core.
                         
	               
	                                          
	                                                 
	                             
 

function mix( value         )         {

	let hash = value >>> 0;

	hash = Math.imul( hash ^ ( hash >>> 16 ), 0x7feb352d );
	hash = Math.imul( hash ^ ( hash >>> 15 ), 0x846ca68b );

	return ( hash ^ ( hash >>> 16 ) ) >>> 0;

}

function hashFork( seed        , salt         )         {

	const saltTerm = Math.floor( Math.abs( salt ) * 1000 ) >>> 0;
	const seedHash = mix( seed );

	return mix( seedHash ^ saltTerm );

}

function createRandomFromSeed( seed         )         {

	let state = seed >>> 0;

	return {
		next() {

			state = ( state + 0x6d2b79f5 ) >>> 0;
			let value = state;

			value = Math.imul( value ^ ( value >>> 15 ), value | 1 );
			value ^= value + Math.imul( value ^ ( value >>> 7 ), value | 61 );

			return ( ( value ^ ( value >>> 14 ) ) >>> 0 ) / 4294967296;

		},
		range( min, max ) {

			return min + this.next() * ( max - min );

		},
		int( min, maxInclusive ) {

			return min + Math.floor( this.next() * ( maxInclusive - min + 1 ) );

		},
		fork( salt ) {

			return createRandomFromSeed( hashFork( seed, salt ) );

		},
	};

}

export function createRandom( seed         )         {

	const normalizedSeed = Math.floor( Math.abs( seed ) * 1000 ) >>> 0;

	return createRandomFromSeed( normalizedSeed );

}
