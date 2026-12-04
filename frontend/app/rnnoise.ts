const assets = "/voice/rnnoise";

type Rnnoise = typeof import("@sapphi-red/web-noise-suppressor");
let model: Promise<{ library: Rnnoise; wasmBinary: ArrayBuffer }> | undefined;

export async function createRnnoiseNode(context: AudioContext) {
  model ??= import("@sapphi-red/web-noise-suppressor").then(async library => ({
    library,
    wasmBinary: await library.loadRnnoise({
      url: `${assets}/rnnoise.wasm`,
      simdUrl: `${assets}/rnnoise_simd.wasm`,
    }),
  })).catch(error => {
    model = undefined;
    throw error;
  });

  const [{ library, wasmBinary }] = await Promise.all([
    model,
    context.audioWorklet.addModule(`${assets}/rnnoiseWorklet.js`),
  ]);
  return new library.RnnoiseWorkletNode(context, { wasmBinary, maxChannels: 1 });
}
