# Valty AI

## Publicar en GitHub
1. Usa tu repositorio `Alexis1560/Valty-ai`.
2. El actualizador ya apunta a `Alexis1560/Valty-ai`.
3. Sube todo (incluida la carpeta `.github`) y después:
   `git tag v1.0 && git push origin v1.0`

GitHub crea el paquete solo. Para actualizar: sube tus cambios y una etiqueta mayor.

Versiones: `v2.29`, `v2.30`, `v3.0`. Parches: `v2.29.1`, `v2.29.2`. Después de `.30` sube el primer número.

## Instalar
La instalación descarga el modelo. Cierra sesión y vuelve a entrar para que aparezca el botón.
    sudo pacman -U valty-ai-1.0-1-any.pkg.tar.zst

## Modelo
Se elige en `/etc/valty-ai.conf`. Cada PC lo descarga de la biblioteca oficial de Ollama en la primera pregunta.

## VALT STORE
- `valty-update --check` devuelve `{"actual", "nueva", "hay"}`
- `valty-update --install` descarga, comprueba e instala (pide contraseña)
