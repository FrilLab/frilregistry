import { clsx } from 'clsx';

export function buttonClasses(active) {
  return clsx('button', { 'button-active': active });
}
