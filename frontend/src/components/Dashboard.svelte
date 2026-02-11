<script>
    import { onMount } from "svelte";

    export let shop = "";

    let connected = false;
    let loading = true;
    let syncing = false;
    let products = [];

    // Status checker
    async function checkStatus() {
        try {
            const res = await fetch(`http://localhost:8000/api/shops/${shop}`);
            const data = await res.json();
            connected = data.connected;
        } catch (e) {
            console.error("API Error", e);
        } finally {
            loading = false;
        }
    }

    // Fetch Products for this specific shop
    async function loadProducts() {
        loading = true;
        try {
            const res = await fetch(
                `http://localhost:8000/api/products?shop_url=${shop}`,
            );
            products = await res.json();
        } catch (e) {
            console.error("Products API Error", e);
        } finally {
            loading = false;
        }
    }

    // Sync Action
    async function syncStore() {
        syncing = true;
        try {
            const res = await fetch(`http://localhost:8000/sync/${shop}`, {
                method: "POST",
            });
            const data = await res.json();
            if (data.status === "success") {
                await loadProducts(); // Refresh list
            }
        } catch (e) {
            alert("Sync Failed");
        } finally {
            syncing = false;
        }
    }

    onMount(() => {
        if (shop) {
            checkStatus();
            loadProducts();
        }
    });
</script>

<div class="max-w-7xl mx-auto py-12 px-4 space-y-10">
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-6">
        <div>
            <nav
                class="flex items-center gap-2 text-xs font-bold text-slate-400 uppercase tracking-widest mb-4"
            >
                <a href="/" class="hover:text-sky-600 transition-colors"
                    >Store</a
                >
                <span>/</span>
                <span class="text-slate-800">Dashboard</span>
            </nav>
            <h1 class="text-4xl font-black text-slate-900 mb-2 tracking-tight">
                Merchant Dashboard
            </h1>
            <div class="flex items-center gap-2">
                <div
                    class={`w-2 h-2 rounded-full ${connected ? "bg-emerald-500 shadow-[0_0_8px_#10b981]" : "bg-rose-500"}`}
                ></div>
                <span class="text-slate-500 text-sm font-semibold">{shop}</span>
            </div>
        </div>

        <button
            on:click={syncStore}
            disabled={syncing || !connected}
            class="px-8 py-4 bg-slate-900 hover:bg-slate-800 disabled:opacity-50 disabled:cursor-not-allowed text-white font-black rounded-2xl shadow-xl shadow-slate-200 flex items-center gap-3 transition-all active:scale-95 group"
        >
            {#if syncing}
                <svg
                    class="animate-spin h-5 w-5 text-white"
                    xmlns="http://www.w3.org/2000/svg"
                    fill="none"
                    viewBox="0 0 24 24"
                >
                    <circle
                        class="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        stroke-width="4"
                    ></circle>
                    <path
                        class="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    ></path>
                </svg>
                Processing...
            {:else}
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    class="h-5 w-5 group-hover:rotate-180 transition-transform duration-700"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                >
                    <path
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        stroke-width="2"
                        d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                    />
                </svg>
                Sync Products
            {/if}
        </button>
    </div>

    <!-- Stats Row -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="bg-white border border-slate-200 p-8 rounded-3xl shadow-sm">
            <div
                class="text-slate-400 text-xs font-bold uppercase tracking-widest mb-2"
            >
                Total Synced
            </div>
            <div class="text-5xl font-black text-slate-900">
                {#if loading}
                    <div class="flex items-center gap-3">
                        <svg
                            class="animate-spin h-8 w-8 text-slate-400"
                            xmlns="http://www.w3.org/2000/svg"
                            fill="none"
                            viewBox="0 0 24 24"
                        >
                            <circle
                                class="opacity-25"
                                cx="12"
                                cy="12"
                                r="10"
                                stroke="currentColor"
                                stroke-width="4"
                            ></circle>
                            <path
                                class="opacity-75"
                                fill="currentColor"
                                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                            ></path>
                        </svg>
                    </div>
                {:else}
                    {products.length}
                {/if}
            </div>
        </div>
        <div class="bg-white border border-slate-200 p-8 rounded-3xl shadow-sm">
            <div
                class="text-slate-400 text-xs font-bold uppercase tracking-widest mb-2"
            >
                Platform
            </div>
            <div class="text-2xl font-black text-slate-800">Shopify</div>
        </div>
        <div class="bg-white border border-slate-200 p-8 rounded-3xl shadow-sm">
            <div
                class="text-slate-400 text-xs font-bold uppercase tracking-widest mb-2"
            >
                Status
            </div>
            <div class="text-2xl font-black text-emerald-600">Active</div>
        </div>
    </div>

    <!-- Synced Products Table -->
    <div
        class="bg-white border border-slate-200 rounded-3xl overflow-hidden shadow-sm"
    >
        <div
            class="p-8 border-b border-slate-100 flex justify-between items-center bg-slate-50/50"
        >
            <h2 class="text-xl font-black text-slate-900">Product Inventory</h2>
            <div class="flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-sky-500"></span>
                <span
                    class="text-xs text-slate-500 font-bold uppercase tracking-widest"
                    >Real-time DB</span
                >
            </div>
        </div>

        {#if products.length === 0}
            <div class="p-24 text-center">
                <div class="text-4xl mb-4">📦</div>
                <h3 class="text-lg font-bold text-slate-800">No data found</h3>
                <p class="text-slate-500 mb-6">
                    Start by syncing your Shopify store inventory.
                </p>
                <button
                    on:click={syncStore}
                    class="text-sky-600 font-bold hover:underline"
                    >Trigger manual sync</button
                >
            </div>
        {:else}
            <div class="overflow-x-auto">
                <table class="w-full text-left text-sm">
                    <thead>
                        <tr
                            class="text-slate-400 font-bold uppercase text-[10px] tracking-tighter bg-slate-50/50 border-b border-slate-100"
                        >
                            <th class="px-8 py-5">Product</th>
                            <th class="px-8 py-5">Handle</th>
                            <th class="px-8 py-5 text-right">Price</th>
                            <th class="px-8 py-5">Last Synced</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {#each products as product}
                            <tr
                                class="hover:bg-slate-50/50 transition-colors group"
                            >
                                <td class="px-8 py-6">
                                    <div class="flex items-center gap-4">
                                        <a
                                            href={`/product/${product.handle}`}
                                            class="w-14 h-14 rounded-2xl overflow-hidden bg-slate-100 flex-shrink-0 border border-slate-200 shadow-sm hover:ring-2 hover:ring-sky-500 transition-all"
                                        >
                                            {#if product.image_url}
                                                <img
                                                    src={product.image_url}
                                                    alt=""
                                                    class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
                                                />
                                            {:else}
                                                <div
                                                    class="w-full h-full bg-slate-200"
                                                ></div>
                                            {/if}
                                        </a>
                                        <div>
                                            <a
                                                href={`/product/${product.handle}`}
                                                class="font-black text-slate-900 text-base hover:text-sky-600 transition-colors"
                                            >
                                                {product.title}
                                            </a>
                                            <div
                                                class="text-[10px] font-mono text-slate-400 uppercase"
                                            >
                                                {product.shopify_variant_id
                                                    .split("/")
                                                    .pop()}
                                            </div>
                                        </div>
                                    </div>
                                </td>
                                <td class="px-8 py-6">
                                    <span
                                        class="px-3 py-1 bg-slate-100 text-slate-600 rounded-full text-xs font-bold"
                                        >{product.handle}</span
                                    >
                                </td>
                                <td class="px-8 py-6 text-right">
                                    <div
                                        class="font-black text-lg text-slate-900"
                                    >
                                        {new Intl.NumberFormat("en-IN", {
                                            style: "currency",
                                            currency: product.currency || "INR",
                                        }).format(product.price)}
                                    </div>
                                </td>
                                <td class="px-8 py-6">
                                    <div class="text-slate-500 font-medium">
                                        {new Date(
                                            product.updated_at,
                                        ).toLocaleDateString()}
                                    </div>
                                    <div class="text-slate-400 text-[10px]">
                                        {new Date(
                                            product.updated_at,
                                        ).toLocaleTimeString([], {
                                            hour: "2-digit",
                                            minute: "2-digit",
                                        })}
                                    </div>
                                </td>
                            </tr>
                        {/each}
                    </tbody>
                </table>
            </div>
        {/if}
    </div>
</div>
