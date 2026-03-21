<script lang="ts">
	import panzoom from 'panzoom';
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

	function hashCode(str: string) {
		let hash = 0;
		for (let i = 0; i < str.length; i++) {
			const char = str.charCodeAt(i);
			hash = (hash << 5) - hash + char;
			hash |= 0; // Convert to a 32-bit integer
		}
		return hash;
	}

	function intToRGB(i: number) {
		const red = (i >> 16) & 0xff;
		const green = (i >> 8) & 0xff;
		const blue = i & 0xff;
		return `rgb(${red},${green},${blue})`;
	}

	function uuidToColor(uuid: string) {
		const hash = hashCode(uuid);
		return intToRGB(hash);
	}

	let instance;

	function initPanzoom(node) {
		instance = panzoom(node);
	}

	const tile_map = new SvelteMap<string, Tile>();
	const equipe_map = new SvelteMap<
		string,
		{
			equipe: Equipe;
			color: string;
		}
	>();

	async function update() {
		const equipes = await Api.get_equipes();

		for (const equipe of equipes) {
			equipe_map.set(equipe.idEquipe, { equipe, color: uuidToColor(equipe.idEquipe) });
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

<div class="grid grid-cols-[1fr_auto]">
	<div class="h-dvh overflow-hidden">
		<div
			class="relative m-4 h-[58rem] w-[58rem] origin-top-left rounded-md border border-foreground bg-foreground"
			use:initPanzoom
		>
			{#each tile_map.values() as tile}
				{#if tile && (tile.planete?.modelePlanete.typePlanete != 'VIDE' || tile.vaisseau || tile.proprietaire.nom)}
					<DropdownMenu>
						<DropdownMenuTrigger
							class="absolute top-0 left-0 h-4 w-4 rounded-xs"
							style={`translate: ${tile.coord_x * 100}% ${tile.coord_y * 100}%; background-color: ${equipe_map.values().find((equipe) => equipe.equipe.nom == tile.proprietaire.nom)?.color};`}
						>
							<Tooltip>
								<TooltipTrigger class="m-0.5 h-3 w-3">
									<div
										class={[
											'absolute top-0 left-0 h-4 w-4 rounded-full',
											tile.planete?.modelePlanete.typePlanete != 'VIDE' &&
												tile.planete?.pointDeVie == 0 &&
												'bg-red-500'
										]}
										style={`background-color: ${equipe_map.values().find((equipe) => equipe.equipe.idEquipe == tile.vaisseau?.proprietaire)?.color};`}
									></div>
									{#if tile.planete?.modelePlanete.typePlanete != 'VIDE'}
										<img
											class="absolute top-0 left-0 h-full w-full"
											src={tile.planete?.modelePlanete.typePlanete == 'CHAMPS_ASTEROIDES'
												? '/assets_2d/planets/champ_asteroides/planet12.svg'
												: `/assets_2d/planets/${tile.planete?.modelePlanete.typePlanete.toLowerCase()}/${tile.planete?.modelePlanete.biome.toLowerCase()}.svg`}
											alt=""
										/>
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
								<DropdownMenuLabel>Nom : {planete.nom}</DropdownMenuLabel>
								<DropdownMenuLabel>Description : {planete.description}</DropdownMenuLabel>
								<DropdownMenuLabel>Propriétaire : {tile.proprietaire.nom}</DropdownMenuLabel>
								<DropdownMenuLabel>Biome : {planete.modelePlanete.biome}</DropdownMenuLabel>
								<DropdownMenuLabel>Type : {planete.modelePlanete.typePlanete}</DropdownMenuLabel>
								<DropdownMenuLabel>Point de vie : {planete.pointDeVie}</DropdownMenuLabel>
								<DropdownMenuLabel>
									Minerais disponible : {planete.mineraiDisponible}
								</DropdownMenuLabel>
								<DropdownMenuLabel>
									Slots de construction : {planete.slotsConstruction}
								</DropdownMenuLabel>
							{/if}
							{#if tile.vaisseau}
								{@const vaisseau = tile.vaisseau}
								<DropdownMenuSeparator />
								<DropdownMenuLabel>{vaisseau.idVaisseau}</DropdownMenuLabel>
								<DropdownMenuLabel>
									Propriétaire : {equipe_map.get(vaisseau.proprietaire)?.equipe.nom ||
										vaisseau.proprietaire}
								</DropdownMenuLabel>
								<DropdownMenuLabel>Type Nom : {vaisseau.type.nom}</DropdownMenuLabel>
								<DropdownMenuLabel>Type Description : {vaisseau.type.description}</DropdownMenuLabel
								>
								<DropdownMenuLabel>
									Capaté de transport : {vaisseau.type.capaciteTransport}
								</DropdownMenuLabel>
								<DropdownMenuLabel>Attaque : {vaisseau.type.attaque}</DropdownMenuLabel>
								<DropdownMenuLabel>
									Point de vie : {vaisseau.pointDeVie}/{vaisseau.type.pointDeVie}
								</DropdownMenuLabel>
								<DropdownMenuLabel>
									Minerais transporté : {vaisseau.mineraiTransporte}
								</DropdownMenuLabel>
							{/if}
						</DropdownMenuContent>
					</DropdownMenu>
				{/if}
			{/each}
		</div>
	</div>
	<div class="grid h-dvh w-xs gap-3 overflow-scroll border-l p-6">
		{#each [...equipe_map.values()].sort((a, b) => (b.equipe.ressources.find((ressource) => ressource.ressource.nom == 'POINT')?.quantite || 0) - (a.equipe.ressources.find((ressource) => ressource.ressource.nom == 'POINT')?.quantite || 0)) as equipe, index}
			<div>
				<div class="flex gap-3 text-xs">
					<div class="h-4 w-4 rounded-full" style={`background-color: ${equipe.color}`}></div>
					{index + 1}# {equipe.equipe.nom} : {equipe.equipe.type}
				</div>
				<div class="mt-2 ml-4 text-[0.5rem]">
					{#each equipe.equipe.ressources.sort( (a, b) => a.ressource.nom.localeCompare(b.ressource.nom) ) as ressource}
						<div>{ressource.ressource.nom} : {ressource.quantite}</div>
					{/each}
				</div>
			</div>
		{/each}
	</div>
</div>
