# Para Claude, al trabajar en este repositorio

- Si la persona quiere **usar** el sistema para una marca, sigue `skills/instalar/SKILL.md`, un paso a la vez.
- Si quiere **cambiar** el sistema, lee `docs/ARQUITECTURA.md`.
- Si quiere un **estilo nuevo**, sigue `docs/NUEVO_ESTILO.md`. Si quiere **ver varias marcas**, `skills/administrar/SKILL.md`.

Reglas:
1. Aquí no entra ningún dato de una marca real, ni ID, ni clave. Los de cada marca van en su hoja. `marca.json` y `entregas/` no se suben.
2. Los datos de la marca se escriben como marcadores con llaves dobles y salen de Variables.
3. Antes de dar algo por terminado: `python3 pruebas/correr.py --todo` y `python3 herramientas/empaquetar.py`.
4. Antes de agregar una regla pregunta: ¿se puede comprobar y protege a la marca? Entonces detiene. Si es gusto o criterio, solo avisa.
5. No debilites una comprobación para que pase una prueba.
6. Español claro, frases cortas y sin guiones largos.
