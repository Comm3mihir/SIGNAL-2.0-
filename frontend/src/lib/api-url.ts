export function apiUrl(path: string): string {
  return path === "/" ? "/backend-health" : path;
}
