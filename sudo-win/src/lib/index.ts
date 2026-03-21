export type Module = {};

export type Planette = {
	identifiant: string;
	nom: string;
	description: string;
	coord_x: number;
	coord_y: number;
	mineraiDisponible: number;
	pointDeVie: number;
	slotsConstruction: number;
	modules: Module[];
	modelePlanete: {
		biome: string;
		typePlanete: string;
		asset: string;
	};
};

export type Ressource = {
	idRessource: string;
	description: string;
	nom: string;
	type: string;
};

export type Vaisseau = {
	nom: string;
	dateProchaineAction: string;
	vitesse: string;
	pointDeVie: number;
	mineraiTransporte: number;
};

export type VaisseauDetail = Vaisseau & {
	idVaisseau: string;
	positionX: number;
	positionY: number;
	type: {
		asset: string;
		attaque: number;
		capaciteTransport: number;
		coutConstruction: number;
		pointDeVie: number;
		vitesse: number;
		nom: string;
		classeVaisseau: string;
		description: string;
	};
};

export type Equipe = {
	idEquipe: string;
	nom: string;
	modules: [];
	vaisseaux: Vaisseau[];
	planetes: Planette[];
	type: 'PRO' | 'ETU';
	ressources: {
		ressouce: Ressource;
		quantite: number;
	}[];
};

export type Tile = {
	coord_x: number;
	coord_y: number;
	planete?: Planette;
	proprietaire: {
		nom: string;
	};
};

export class Api {
	static async request<T>(method: string, url: string): Promise<T> {
		return (
			await fetch(`${import.meta.env.VITE_API_URL}/${url}`, {
				method,
				headers: {
					Authorization: `Bearer ${import.meta.env.VITE_TOKEN}`
				}
			})
		).json();
	}

	static async get_map(
		x_min: number,
		x_max: number,
		y_min: number,
		y_max: number
	): Promise<Tile[]> {
		return Api.request(
			'GET',
			`monde/map?x_range=${Math.max(x_min, 0)},${Math.min(x_max, 58)}&y_range=${Math.max(y_min, 0)},${Math.min(y_max, 58)}`
		);
	}

	static async get_equipes(): Promise<Equipe[]> {
		return Api.request('GET', `equipes`);
	}

	static async get_equipe(id: string): Promise<Equipe> {
		return Api.request('GET', `equipes/${id}`);
	}

	static async get_equipe_vaisseaux(id: string): Promise<VaisseauDetail[]> {
		return Api.request('GET', `equipes/${id}/vaisseaux`);
	}

	static async get_equipe_vaisseaux(id: string): Promise<VaisseauDetail[]> {
		return Api.request('GET', `equipes/${id}/vaisseaux`);
	}
}
