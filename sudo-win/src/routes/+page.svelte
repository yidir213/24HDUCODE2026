<script lang="ts">
	import { Api, type Tile, type VaisseauDetail } from '$lib';
	import { SvelteMap } from 'svelte/reactivity';

	const tile_map = new SvelteMap<string, Tile>();
	const vaisseau_map = new SvelteMap<string, VaisseauDetail>();

	async function update_tiles() {
		const vaisseaux = await Api.get_equipe_vaisseaux(import.meta.env.VITE_TEAM_ID);

		for (const vaisseau of vaisseaux) {
			vaisseau_map.set(vaisseau.idVaisseau, vaisseau);

			const tiles = await Api.get_map(
				vaisseau.positionX - 8,
				vaisseau.positionX + 8,
				vaisseau.positionY - 8,
				vaisseau.positionY + 8
			);

			for (const tile of tiles) {
				tile_map.set(`${tile.coord_x}:${tile.coord_y}`, tile);
			}
		}

		setTimeout(update_tiles, 5000);
	}

	// update_tiles();

	// async function update_vaiseaux() {
	// 	const equipes = await Api.get_equipes();

	// 	for (const equipe of equipes) {
	// 		const vaisseaux = await Api.get_equipe_vaisseaux(equipe.idEquipe);

	// 		console.log(vaisseaux);

	// 		for (const vaisseau of vaisseaux) {
	// 			vaisseau_map.set(vaisseau.idVaisseau, vaisseau);
	// 		}
	// 	}

	// 	console.log(vaisseau_map);

	// 	setTimeout(update_vaiseaux, 5000);
	// }

	// update_vaiseaux();
</script>

<div class="relative">
	{#each tile_map.values() as tile}
		<img
			class={['absolute h-8 w-8 border-none']}
			style={`translate: ${tile.coord_x * 100}% ${tile.coord_y * 100}%;`}
			src={`/assets_2d/planets/${tile.planete?.modelePlanete.typePlanete.toLowerCase()}/${tile.planete?.modelePlanete.biome.toLowerCase()}.svg`}
			alt=""
		/>
	{/each}
	{#each vaisseau_map.values() as vaisseau}
		<img
			class="absolute h-8 w-8 border-none"
			style={`translate: ${vaisseau.positionX * 100}% ${vaisseau.positionY * 100}%;`}
			src={`/assets_2d/vaisseaux_2D/${vaisseau.nom.toLowerCase().replaceAll('é', 'e').replaceAll(' ', '_').replaceAll('1', '2').replaceAll('0', '1')}.png`}
			alt=""
		/>
	{/each}
</div>
