<script>
    import { addToCart } from "../store/cart.js";
    export let product;

    function handleAddToCart() {
        addToCart(product);
        // Using a more subtle notification could be better, but keep alert for now or use a custom toast
    }

    async function handleBuyNow() {
        const shopUrl = product.shop_url;

        // 1. Get Storefront Access Token from our backend
        try {
            const resp = await fetch(
                `http://localhost:8000/api/shop/status?shop_url=${shopUrl}`,
            );
            const data = await resp.json();
            const storefrontToken = data.storefront_access_token;

            if (storefrontToken) {
                // 2. Use Storefront API to create a checkout
                const query = `
                    mutation checkoutCreate($input: CheckoutCreateInput!) {
                        checkoutCreate(input: $input) {
                            checkout { webUrl }
                            checkoutUserErrors { message }
                        }
                    }
                `;
                const variables = {
                    input: {
                        lineItems: [
                            {
                                variantId: product.shopify_variant_id,
                                quantity: 1,
                            },
                        ],
                    },
                };

                // Create Storefront Checkout
                const sfResp = await fetch(
                    `https://${shopUrl}/api/2025-01/graphql.json`,
                    {
                        method: "POST",
                        headers: {
                            "X-Shopify-Storefront-Access-Token":
                                storefrontToken,
                            "Content-Type": "application/json",
                        },
                        body: JSON.stringify({ query, variables }),
                    },
                );

                const sfData = await sfResp.json();

                if (sfData.errors) {
                    console.error("GraphQL Errors:", sfData.errors);
                    throw new Error("GraphQL Error");
                }

                if (sfData.data?.checkoutCreate?.checkout?.webUrl) {
                    window.location.href =
                        sfData.data.checkoutCreate.checkout.webUrl;
                    return;
                }
            }
        } catch (e) {
            console.error(
                "Storefront Checkout failed, falling back to permalink",
                e,
            );
        }

        // Fallback to Permalink
        const numericVariantId = product.shopify_variant_id.split("/").pop();
        const checkoutUrl = `https://${shopUrl}/cart/${numericVariantId}:1`;
        window.location.href = checkoutUrl;
    }

    // Currency Formatter
    const formatPrice = (price, currency) => {
        return new Intl.NumberFormat("en-IN", {
            style: "currency",
            currency: currency || "INR",
        }).format(price);
    };
</script>

<div
    class="w-full max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-16 items-start py-12 px-4"
>
    <!-- Image Gallery Section -->
    <div
        class="relative group rounded-[32px] overflow-hidden bg-white border border-slate-200 shadow-2xl shadow-slate-200/50 aspect-square"
    >
        {#if product.image_url}
            <img
                src={product.image_url}
                alt={product.title}
                class="w-full h-full object-cover transform transition-transform duration-700 group-hover:scale-105"
                style="view-transition-name: product-{product.handle};"
            />
        {:else}
            <div
                class="w-full h-[500px] flex items-center justify-center text-slate-300 bg-slate-50"
            >
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    class="h-20 w-20"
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
    </div>

    <!-- Product Info Section -->
    <div class="flex flex-col space-y-10 py-4">
        <!-- Breadcrumb & Status -->
        <div class="flex items-center gap-3">
            <span
                class="px-3 py-1 bg-emerald-50 text-emerald-600 text-[10px] font-black uppercase tracking-widest rounded-full border border-emerald-100"
            >
                In Stock
            </span>
            <span
                class="text-[10px] font-bold text-slate-400 uppercase tracking-widest"
            >
                SKU: {product.shopify_variant_id.split("/").pop()}
            </span>
        </div>

        <!-- Header -->
        <div>
            <h1
                class="text-5xl font-black text-slate-900 mb-6 leading-[1.1] tracking-tight"
            >
                {product.title}
            </h1>

            <!-- PRICING -->
            <div class="flex items-center gap-4">
                <span class="text-4xl font-black text-slate-900 italic">
                    {formatPrice(product.price, product.currency)}
                </span>
                <span class="text-lg text-slate-400 line-through font-medium">
                    {formatPrice(
                        parseFloat(product.price) * 1.5,
                        product.currency,
                    )}
                </span>
            </div>
        </div>

        <!-- Description -->
        <div
            class="prose prose-slate max-w-none text-slate-600 leading-relaxed text-lg font-medium"
        >
            {@html product.description ||
                "<p>Explore the unique features of our premium selection. High-quality materials and craftsmanship guaranteed.</p>"}
        </div>

        <!-- Actions -->
        <div class="pt-10 space-y-4">
            <button
                on:click={handleAddToCart}
                class="w-full py-5 bg-slate-900 hover:bg-slate-800 text-white font-black text-xl rounded-2xl shadow-xl shadow-slate-200 transform transition active:scale-95 flex items-center justify-center gap-3"
            >
                Add to Cart
            </button>

            <button
                on:click={handleBuyNow}
                class="w-full py-5 bg-white hover:bg-slate-50 text-slate-900 font-bold text-lg rounded-2xl border-2 border-slate-900 transition-all flex items-center justify-center gap-3"
            >
                <img
                    src="https://cdn.shopify.com/s/files/1/0550/7904/3251/files/Shop_Pay_Logo_2.png?v=1658421067"
                    alt="Shop Pay"
                    class="h-6"
                />
                Direct Checkout
            </button>
        </div>

        <!-- Metadata -->
        <div class="pt-8 grid grid-cols-2 gap-4 border-t border-slate-100">
            <div>
                <div
                    class="text-[10px] font-bold text-slate-400 uppercase mb-1"
                >
                    Source Store
                </div>
                <div class="text-sm font-bold text-slate-700">
                    {product.shop_url}
                </div>
            </div>
            <div>
                <div
                    class="text-[10px] font-bold text-slate-400 uppercase mb-1"
                >
                    Sync Date
                </div>
                <div class="text-sm font-bold text-slate-700">
                    {new Date(product.updated_at).toLocaleDateString()}
                </div>
            </div>
        </div>
    </div>
</div>
