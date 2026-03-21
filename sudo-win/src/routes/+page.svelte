<script lang="ts">
	import { api_url } from '$lib';

	const height = 58 * 16;
	const width = 58 * 16;

	fetch(api_url, {
		headers: {
			authorize: `Bearer ${import.meta.env.VITE_TOKEN}`
		}
	});
</script>

<canvas {height} {width}></canvas>
