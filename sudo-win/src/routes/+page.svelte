<script lang="ts">
	import { Api, type Equipe, type Tile } from '$lib';
	import {
		DropdownMenuTrigger,
		DropdownMenu,
		DropdownMenuContent,
		DropdownMenuSeparator
	} from '$lib/components/ui/dropdown-menu';
	import DropdownMenuLabel from '$lib/components/ui/dropdown-menu/dropdown-menu-label.svelte';
	import TooltipContent from '$lib/components/ui/tooltip/tooltip-content.svelte';
	import TooltipTrigger from '$lib/components/ui/tooltip/tooltip-trigger.svelte';
	import Tooltip from '$lib/components/ui/tooltip/tooltip.svelte';
	import { SvelteMap } from 'svelte/reactivity';

	const tile_map = new SvelteMap<string, Tile>();
	const equipe_map = new SvelteMap<string, Equipe>();

	async function update() {
		const equipes = await Api.get_equipes();

		for (const equipe of equipes) {
			equipe_map.set(equipe.idEquipe, equipe);
		}

		for (let x = 0; x < 58; x += 17) {
			for (let y = 0; y < 58; y += 17) {
				const tiles = await Api.get_map(x, x + 17, y, y + 17);

				for (const tile of tiles) {
					tile_map.set(`${tile.coord_x}:${tile.coord_y}`, tile);
				}
			}
		}

		update();
	}

	update();
</script>

<div class="relative">
	{#each tile_map.values() as tile}
		{#if tile && (tile.planete?.modelePlanete.typePlanete != 'VIDE' || tile.vaisseau || tile.proprietaire.nom)}
			<DropdownMenu>
				<DropdownMenuTrigger
					class={[
						'absolute top-0 left-0 h-8 w-8 rounded-full',
						tile.proprietaire.nom && 'bg-amber-300',
						tile.vaisseau?.proprietaire == import.meta.env.VITE_TEAM_ID
							? 'bg-blue-500'
							: tile.vaisseau && 'bg-red-500',
						tile.planete?.modelePlanete.typePlanete != 'VIDE' &&
							tile.planete?.pointDeVie == 0 &&
							'bg-orange-500'
					]}
					style={`translate: ${tile.coord_x * 100}% ${tile.coord_y * 100}%;`}
				>
					<Tooltip>
						<TooltipTrigger class="h-8 w-8">
							{#if tile.planete?.modelePlanete.typePlanete != 'VIDE'}
								<img
									class="absolute top-0 left-0 h-full w-full"
									src={tile.planete?.modelePlanete.typePlanete == 'CHAMPS_ASTEROIDES'
										? '/assets_2d/planets/champ_asteroides/planet12.svg'
										: `/assets_2d/planets/${tile.planete?.modelePlanete.typePlanete.toLowerCase()}/${tile.planete?.modelePlanete.biome.toLowerCase()}.svg`}
									alt=""
								/>
							{/if}
							{#if tile.proprietaire.nom}
								<p class="absolute top-0 left-0 h-full w-full text-xs">
									{tile.proprietaire.nom}
								</p>
							{/if}
							{#if tile.vaisseau}
								<img
									class="absolute top-0 left-0 h-full w-full"
									src={`/assets_2d/vaisseaux_2D/${tile.vaisseau.type.asset}.png`}
									alt=""
								/>
							{/if}
						</TooltipTrigger>
						<TooltipContent>
							{#if tile.planete}
								{@const planete = tile.planete}
								{planete.coord_x}, {planete.coord_y}
							{/if}
						</TooltipContent>
					</Tooltip>
				</DropdownMenuTrigger>
				<DropdownMenuContent class="w-md">
					{#if tile.planete}
						{@const planete = tile.planete}
						<DropdownMenuLabel>{planete.identifiant}</DropdownMenuLabel>
						<DropdownMenuLabel>{planete.nom}</DropdownMenuLabel>
						<DropdownMenuLabel>Description : {planete.description}</DropdownMenuLabel>
						<DropdownMenuLabel>Biome : {planete.modelePlanete.biome}</DropdownMenuLabel>
						<DropdownMenuLabel>Type : {planete.modelePlanete.typePlanete}</DropdownMenuLabel>
						<DropdownMenuLabel>Point de vie : {planete.pointDeVie}</DropdownMenuLabel>
						<DropdownMenuLabel>Minerais disponible : {planete.mineraiDisponible}</DropdownMenuLabel>
						<DropdownMenuLabel>
							Slots de construction : {planete.slotsConstruction}
						</DropdownMenuLabel>
					{/if}
					{#if tile.vaisseau}
						{@const vaisseau = tile.vaisseau}
						<DropdownMenuSeparator />
						<DropdownMenuLabel>{vaisseau.idVaisseau}</DropdownMenuLabel>
						<DropdownMenuLabel>
							Propriétaire : {equipe_map.get(vaisseau.proprietaire)?.nom || vaisseau.proprietaire}
						</DropdownMenuLabel>
						<DropdownMenuLabel>Type Nom : {vaisseau.type.nom}</DropdownMenuLabel>
						<DropdownMenuLabel>Type Description : {vaisseau.type.description}</DropdownMenuLabel>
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
