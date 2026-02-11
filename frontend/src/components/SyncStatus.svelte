<script>
  import { onMount, onDestroy } from "svelte";

  let status = "Connecting...";
  let lastSync = null;
  let socket;
  let message = "";
  let showMessage = false;
  let retryInterval;

  function connect() {
    socket = new WebSocket("ws://localhost:8000/ws/sync-status");

    socket.onopen = () => {
      status = "Connected";
      if (retryInterval) {
        clearInterval(retryInterval);
        retryInterval = null;
      }
    };

    socket.onmessage = (event) => {
      const data = event.data;
      message = data;
      lastSync = new Date().toLocaleTimeString();
      showMessage = true;
      setTimeout(() => {
        showMessage = false;
      }, 5000);
    };

    socket.onclose = () => {
      status = "Disconnected";
      if (!retryInterval) {
        retryInterval = setInterval(connect, 3000); // Retry every 3s
      }
    };

    socket.onerror = (err) => {
      // Handle explicit errors
      status = "Error";
      socket.close(); // Ensure close event fires to trigger retry
    };
  }

  onMount(() => {
    connect();
  });

  onDestroy(() => {
    if (socket) {
      socket.close();
    }
    if (retryInterval) {
      clearInterval(retryInterval);
    }
  });
</script>

<div class="flex flex-col items-end gap-2">
  <!-- Status Badge -->
  <div class="flex items-center gap-3">
    {#if showMessage}
      <div
        class="bg-sky-50 text-sky-700 text-[11px] font-bold px-3 py-1.5 rounded-lg border border-sky-100 animate-in fade-in slide-in-from-right-4 duration-500"
      >
        {message}
      </div>
    {/if}

    <div
      class="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-50 border border-slate-200"
    >
      <div
        class={`w-2 h-2 rounded-full shadow-[0_0_8px] transition-colors duration-500 ${
          status === "Connected"
            ? "bg-emerald-500 shadow-emerald-500/50"
            : status === "Connecting..."
              ? "bg-amber-400 shadow-amber-400/50 animate-pulse"
              : "bg-rose-500 shadow-rose-500/50"
        }`}
      ></div>
      <span class="text-[11px] font-bold text-slate-600 tracking-tight"
        >{status}</span
      >
    </div>
  </div>
</div>

<style>
  /* Simple entry animation */
  @keyframes bounce-in {
    0% {
      opacity: 0;
      transform: translateY(-20px);
    }
    100% {
      opacity: 1;
      transform: translateY(0);
    }
  }
  .animate-bounce-in {
    animation: bounce-in 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
  }
</style>
