# Brancher l'Ollama local sur l'application déployée

_Rédigé le 2026-09-10._

## Pourquoi ce montage

La page **« réflexion »** (`pages/8_reflection.py`, via `utils/reflection_engine.py`) appelle
un serveur Ollama. Installer Ollama sur le VPS n'était pas envisageable : la machine tourne
déjà à environ 1,8× sa capacité CPU, et un modèle local demanderait plusieurs gigaoctets sur
les 7,7 Go restants — au détriment de PedagoBridge et de CertiSkool, qui partagent le serveur.

Le choix retenu : **l'Ollama qui tourne sur ta machine sert le serveur, à la demande**, par un
tunnel SSH inverse. Quand le tunnel est ouvert, la page fonctionne. Quand il est fermé, elle
se dégrade proprement — les sept autres pages ne s'en aperçoivent pas.

## Ouvrir le tunnel

Depuis ta machine, Ollama devant tourner en local (`ollama serve`) :

```bash
ssh -N -R 11434:localhost:11434 root@72.60.132.58
```

`-R 11434:localhost:11434` publie le port 11434 **du serveur** et le renvoie vers le 11434 de
**ta** machine. `-N` : pas de shell, le tunnel seulement. Laisse la fenêtre ouverte le temps
d'utiliser la page.

## Le réglage qui n'est pas évident

Par défaut, `sshd` ne lie un port renvoyé qu'à `127.0.0.1` du serveur. Or le conteneur Docker
a sa propre boucle locale : pour lui, `127.0.0.1` c'est lui-même, pas l'hôte. Le tunnel doit
donc écouter sur l'interface que voit le conteneur.

Sur le serveur, une fois pour toutes :

```bash
# /etc/ssh/sshd_config
GatewayPorts clientspecified
```

```bash
systemctl reload sshd
```

Puis, côté client, lier explicitement à la passerelle Docker :

```bash
ssh -N -R 172.17.0.1:11434:localhost:11434 root@72.60.132.58
```

C'est `172.17.0.1` que le conteneur atteint sous le nom `host.docker.internal`, grâce au
`extra_hosts: host-gateway` du `docker-compose.yml`.

## Vérifier

Depuis le serveur, tunnel ouvert :

```bash
curl -s http://172.17.0.1:11434/api/tags | head -c 200
```

Depuis le conteneur :

```bash
docker exec quranllm python -c "import urllib.request; print(urllib.request.urlopen('http://host.docker.internal:11434/api/tags', timeout=5).status)"
```

Une réponse `200` et la liste de tes modèles : le montage est bon.

## Choisir le modèle

Le nom du modèle est lu dans `OLLAMA_MODEL`, `llama3` par défaut. Il doit correspondre à un
modèle **présent sur ta machine** (`ollama list`). Pour en changer sans reconstruire l'image :

```bash
cd /opt/quranllm
OLLAMA_MODEL=mistral docker compose up -d
```

## Les limites, dites franchement

- **Le tunnel est manuel.** Fermé, la page « réflexion » ne répond plus. C'est assumé : elle
  sert à toi, pas au public.
- **Ta machine devient une dépendance de production.** Acceptable ici parce que le service est
  derrière un mot de passe et destiné à un usage interne. Ce montage ne conviendrait pas à un
  service ouvert.
- **La latence s'ajoute** : chaque appel fait l'aller-retour jusqu'à ta connexion. D'où le
  `OLLAMA_TIMEOUT` à 20 s et le `proxy_read_timeout` à 300 s dans le vhost.
