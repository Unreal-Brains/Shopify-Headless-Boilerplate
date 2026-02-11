<script>
    export let product;
    // Svelte 5 prop compatibility
    let { ...rest } = $$props;

    const formatPrice = (price, currency) => {
        return new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: currency || "INR",
        }).format(price);
    };
</script>

<a
    href={`/product/${product.handle}`}
    class="group relative block w-full transform transition-all hover:-translate-y-3 duration-500"
>
    <div
        class="bg-white border border-slate-200 rounded-[32px] overflow-hidden shadow-sm hover:shadow-2xl hover:shadow-slate-200 transition-all flex flex-col h-full"
    >
        <!-- Image Area -->
        <div class="relative h-72 overflow-hidden bg-slate-50">
            {#if product.image_url}
                <img
                    src={product.image_url}
                    alt={product.title}
                    class="w-full h-full object-cover transition-transform duration-1000 group-hover:scale-110"
                    style="view-transition-name: product-{product.handle};"
                />
            {:else}
                <div
                    class="w-full h-full flex items-center justify-center text-slate-300"
                >
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        class="h-12 w-12"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                    >
                        <path
                            stroke-linecap="round"
                            stroke-linejoin="round"
                            stroke-width="1"
                            d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                        />
                    </svg>
                </div>
            {/if}

            <!-- Shop Badge -->
            <div class="absolute top-4 left-4">
                <span
                    class="px-3 py-1 bg-white/90 backdrop-blur-md text-[9px] font-black text-slate-800 uppercase tracking-widest rounded-full shadow-sm border border-white"
                >
                    {product.shop_url.split(".")[0]}
                </span>
            </div>
        </div>

        <!-- Content -->
        <div class="p-8 flex flex-col flex-grow justify-between bg-white">
            <div>
                <h3
                    class="text-xl font-black text-slate-900 mb-2 leading-tight group-hover:text-sky-600 transition-colors"
                >
                    {product.title}
                </h3>
                <p class="text-sm text-slate-500 font-medium line-clamp-2">
                    {product.description ||
                        "Premium product curated from Shopify inventory."}
                </p>
            </div>

            <div class="mt-8 flex items-center justify-between">
                <span class="text-2xl font-black text-slate-900 italic">
                    {formatPrice(product.price, product.currency)}
                </span>
                <div
                    class="w-10 h-10 rounded-full bg-slate-900 group-hover:bg-sky-600 flex items-center justify-center text-white transition-colors"
                >
                    <svg
                        xmlns="http://www.w3.org/2000/svg"
                        class="h-5 w-5"
                        viewBox="0 0 20 20"
                        fill="currentColor"
                    >
                        <path
                            fill-rule="evenodd"
                            d="M10.293 3.293a1 1 0 011.414 0l6 6a1 1 0 010 1.414l-6 6a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-4.293-4.293a1 1 0 010-1.414z"
                            clip-rule="evenodd"
                        />
                    </svg>
                </div>
            </div>
        </div>
    </div>
</a>
