<script lang="ts">
	import { Api, type Tile, type VaisseauDetail } from '$lib';
	import {
		DropdownMenuTrigger,
		DropdownMenu,
		DropdownMenuContent,
		DropdownMenuSeparator
	} from '$lib/components/ui/dropdown-menu';
	import DropdownMenuLabel from '$lib/components/ui/dropdown-menu/dropdown-menu-label.svelte';
	import { SvelteMap } from 'svelte/reactivity';

	type TileInfo = {
		tile?: Tile;
		vaisseau?: VaisseauDetail;
	};

	const tile_map = new SvelteMap<string, TileInfo>();

	for (let x = 0; x < 58; x++) {
		for (let y = 0; y < 58; y++) {
			tile_map.set(`${x}:${y}`, {});
		}
	}

	async function update_tiles() {
		for (let x = 0; x < 58; x += 17) {
			for (let y = 0; y < 58; y += 17) {
				const tiles = await Api.get_map(x, x + 17, y, y + 17);

				for (const tile of tiles) {
					const current_tile = tile_map.get(`${tile.coord_x}:${tile.coord_y}`) as TileInfo;

					current_tile.tile = tile;

					if (tile.proprietaire.vaisseaux.length) {
						console.log(tile.proprietaire);
					}

					tile_map.set(`${tile.coord_x}:${tile.coord_y}`, { ...current_tile });
				}
			}
		}

		const vaisseaux = await Api.get_equipe_vaisseaux(import.meta.env.VITE_TEAM_ID);

		for (let x = 0; x < 58; x++) {
			for (let y = 0; y < 58; y++) {
				const current_tile = tile_map.get(`${x}:${y}`) as TileInfo;

				current_tile.vaisseau = undefined;

				tile_map.set(`${x}:${y}`, { ...current_tile });
			}
		}

		for (const vaisseau of vaisseaux) {
			const current_tile = tile_map.get(`${vaisseau.positionX}:${vaisseau.positionY}`) as TileInfo;

			current_tile.vaisseau = vaisseau;

			tile_map.set(`${vaisseau.positionX}:${vaisseau.positionY}`, { ...current_tile });
		}

		setTimeout(update_tiles, 5000);
	}

	update_tiles();
</script>

<div class="relative">
	{#each tile_map.values() as tile}
		{#if tile.tile}
			<DropdownMenu>
				<DropdownMenuTrigger
					class={[
						'absolute top-0 left-0 h-8 w-8',
						tile.tile.proprietaire.nom && 'bg-amber-300',
						tile.vaisseau && 'bg-blue-500',
						tile.tile.planete?.modelePlanete.typePlanete != 'VIDE' &&
							tile.tile.planete?.pointDeVie == 0 &&
							'bg-red-500'
					]}
					style={`translate: ${tile.tile.coord_x * 100}% ${tile.tile.coord_y * 100}%;`}
				>
					{#if tile.tile.planete?.modelePlanete.typePlanete != 'VIDE'}
						<img
							class="absolute top-0 left-0 h-full w-full"
							src={tile.tile.planete?.modelePlanete.typePlanete == 'CHAMPS_ASTEROIDES'
								? '/assets_2d/planets/champ_asteroides/planet12.svg'
								: `/assets_2d/planets/${tile.tile.planete?.modelePlanete.typePlanete.toLowerCase()}/${tile.tile.planete?.modelePlanete.biome.toLowerCase()}.svg`}
							alt=""
						/>
					{/if}

					{#if tile.tile.proprietaire.nom}
						<p class="absolute top-0 left-0 h-full w-full text-xs">
							{tile.tile.proprietaire.nom}
						</p>
					{/if}
					{#if tile.vaisseau}
						<img
							class="absolute top-0 left-0 h-full w-full"
							src={`/assets_2d/vaisseaux_2D/${tile.vaisseau.type.asset}.png`}
							alt=""
						/>
					{/if}
				</DropdownMenuTrigger>
				<DropdownMenuContent class="w-md">
					{#if tile.tile.planete}
						{@const planete = tile.tile.planete}
						<DropdownMenuLabel>{planete.identifiant}</DropdownMenuLabel>
						<DropdownMenuLabel>
							{planete.nom} : {planete.coord_x},{planete.coord_y}</DropdownMenuLabel
						>
						<DropdownMenuLabel>Description : {planete.description}</DropdownMenuLabel>
						<DropdownMenuLabel>Biome : {planete.modelePlanete.biome}</DropdownMenuLabel>
						<DropdownMenuLabel>Type : {planete.modelePlanete.typePlanete}</DropdownMenuLabel>
						<DropdownMenuLabel>Point de vie : {planete.pointDeVie}</DropdownMenuLabel>
						<DropdownMenuLabel>Minerais disponible : {planete.mineraiDisponible}</DropdownMenuLabel>
						<DropdownMenuLabel
							>Slots de construction : {planete.slotsConstruction}</DropdownMenuLabel
						>
					{/if}
					{#if tile.vaisseau}
						{@const vaisseau = tile.vaisseau}
						<DropdownMenuSeparator />
						<DropdownMenuLabel>{vaisseau.idVaisseau}</DropdownMenuLabel>
						<DropdownMenuLabel>
							{vaisseau.nom} : {vaisseau.positionX},{vaisseau.positionY}</DropdownMenuLabel
						>
						<DropdownMenuLabel>
							Classe de vaisseau : {vaisseau.type.classeVaisseau}</DropdownMenuLabel
						>
						<DropdownMenuLabel>Nom : {vaisseau.type.nom}</DropdownMenuLabel>
						<DropdownMenuLabel>Description : {vaisseau.type.description}</DropdownMenuLabel>
						<DropdownMenuLabel>
							Capaté de transport : {vaisseau.type.capaciteTransport}</DropdownMenuLabel
						>
						<DropdownMenuLabel>Attaque : {vaisseau.type.attaque}</DropdownMenuLabel>
						<DropdownMenuLabel>
							Point de vie : {vaisseau.pointDeVie}/{vaisseau.type.pointDeVie}</DropdownMenuLabel
						>
						<DropdownMenuLabel>
							Prochaine action dans : {new Date(vaisseau.dateProchaineAction).toLocaleTimeString()}
						</DropdownMenuLabel>
						<DropdownMenuLabel>
							Minerais transporté : {vaisseau.mineraiTransporte}
						</DropdownMenuLabel>
						<DropdownMenuLabel>Vitesse : {vaisseau.vitesse}</DropdownMenuLabel>
					{/if}
				</DropdownMenuContent>
			</DropdownMenu>
		{/if}
	{/each}
</div>
