export const preferenceKey = 'cs2fb.language';

export function initialLanguage() {
  try {
    const saved = localStorage.getItem(preferenceKey) ?? localStorage.getItem('cs2kit.language');
    if (saved === 'en' || saved === 'zh-CN') return saved;
  } catch {
    // Local storage may be unavailable in a private window.
  }
  return /^zh(?:-|$)/i.test(navigator.language) ? 'zh-CN' : 'en';
}
