declare module '*.wasm' {
  const module: WebAssembly.Module;
  export default module;
}

// @jsquash's typings expect DOM's ImageData and its own Emscripten namespace;
// the Workers runtime has neither (iiifCropRender.ts polyfills ImageData).
declare class ImageData {
  constructor(data: Uint8ClampedArray, width: number, height: number);
  readonly data: Uint8ClampedArray;
  readonly width: number;
  readonly height: number;
}
declare namespace EmscriptenWasm {
  type Module = any;
  type ModuleOpts = any;
  type ModuleFactory<T> = (opts?: any) => Promise<T>;
}
