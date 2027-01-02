// MIT © 2026 Akihiro Oyamada; source: yomotsu/vegetation aade61cb2eec00aa8297df683ebe2cd10d085504
// Mechanical type-strip and relative .mjs import rewrite; LICENSE in vendor_core.
                                                                                

                                                                                                                         

const regenerators = new Map                            ();

export function registerTextureRegenerator( type        , regenerator                     )       {

	if ( type.length === 0 ) {
		throw new RangeError( 'Texture generator type must not be empty' );
	}

	regenerators.set( type, regenerator );

}

export function regenerateTexture( data                , textureName        , color         )              {

	const texture = data.textures[ textureName ];
	const definition = data.textureGenerators?.[ textureName ];

	if ( texture === undefined || definition === undefined ) {
		throw new Error( `Texture cannot be regenerated: ${ textureName }` );
	}

	const regenerator = regenerators.get( definition.type );

	if ( regenerator === undefined ) {
		throw new Error( `Unknown texture generator type: ${ definition.type }` );
	}

	return regenerator( texture, definition, color );

}
