/** Cloudflare Turnstile in the page: a `use:` action that draws the check and hands over its token. */

type Api = {
  render: (el: HTMLElement, o: Record<string, unknown>) => string;
  remove: (id: string) => void;
};
const SRC = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
let loading: Promise<Api> | null = null;

function loadApi(): Promise<Api> {
  loading ??= new Promise<Api>((resolve, reject) => {
    const s = document.createElement('script');
    s.src = SRC;
    s.onload = () => resolve((window as unknown as { turnstile: Api }).turnstile);
    s.onerror = () => {
      loading = null; // a later try may load it
      s.remove();
      reject(new Error('turnstile script'));
    };
    document.head.append(s);
  });
  return loading;
}

export type TurnstileOptions = {
  siteKey: string;
  language: string;
  onToken: (token: string) => void;
  onFail: () => void;
};

export function turnstile(el: HTMLElement, o: TurnstileOptions) {
  let id: string | null = null;
  let gone = false;
  loadApi()
    .then((api) => {
      if (gone) return;
      id = api.render(el, {
        sitekey: o.siteKey,
        language: o.language,
        callback: o.onToken,
        'error-callback': () => {
          o.onFail();
          return true;
        },
      });
    })
    .catch(() => !gone && o.onFail());
  return {
    destroy() {
      gone = true;
      if (id) loadApi().then((api) => api.remove(id!));
    },
  };
}
