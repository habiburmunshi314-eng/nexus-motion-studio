// MIT © 2026 Akihiro Oyamada; source: yomotsu/vegetation aade61cb2eec00aa8297df683ebe2cd10d085504
// Mechanical type-strip and relative .mjs import rewrite; LICENSE in vendor_core.
                                                                 

export class MeshBuilder {

	        _positions           = [];
	        _normals           = [];
	        _uvs           = [];
	        _colors           = [];
	        _windWeights           = [];
	        _impostorCards           = [];
	        _indices           = [];
	        _groups              = [];
	        _currentPartIndex = 0;

	get vertexCount()         {

		return this._positions.length / 3;

	}

	addVertex( p      , n      , uv                    , color        , wind        , impostorCard = 0 )         {

		const index = this._positions.length / 3;

		this._positions.push( p[ 0 ], p[ 1 ], p[ 2 ] );
		this._normals.push( n[ 0 ], n[ 1 ], n[ 2 ] );
		this._uvs.push( uv[ 0 ], uv[ 1 ] );
		this._colors.push( color[ 0 ], color[ 1 ], color[ 2 ] );
		this._windWeights.push( wind );
		this._impostorCards.push( impostorCard );

		return index;

	}

	addTriangle( a        , b        , c         )       {

		const start = this._indices.length;

		this._indices.push( a, b, c );

		const lastGroup = this._groups[ this._groups.length - 1 ];

		if ( lastGroup !== undefined && lastGroup.partIndex === this._currentPartIndex && lastGroup.start + lastGroup.count === start ) {

			lastGroup.count += 3;

		} else {

			this._groups.push( { start, count: 3, partIndex: this._currentPartIndex } );

		}

	}

	beginGroup( partIndex         )       {

		this._currentPartIndex = partIndex;

	}

	get triangleCount()         {

		return this._indices.length / 3;

	}

	build()           {

		return {
			positions: new Float32Array( this._positions ),
			normals: new Float32Array( this._normals ),
			uvs: new Float32Array( this._uvs ),
			colors: new Float32Array( this._colors ),
			windWeight: new Float32Array( this._windWeights ),
			impostorCard: new Float32Array( this._impostorCards ),
			indices: new Uint32Array( this._indices ),
			groups: this._groups.map( ( group ) => ( { ...group } ) ),
		};

	}

}
