# Déploiement — quran.qalam-software.fr

_Rédigé le 2026-09-10._

## Ce qu'il faut savoir avant de commencer

**La machine cible est saturée.** Le VPS `72.60.132.58` tourne à une charge moyenne d'environ
15 sur 8 cœurs, avec 57 conteneurs, dont un validateur blockchain qui consomme à lui seul deux
cœurs et demi. C'est pour cette raison que le `docker-compose.yml` pose des limites explicites
de CPU et de mémoire, et qu'**aucun Ollama n'est installé sur le serveur**.

**Ce dépôt est public.** Aucun mot de passe, aucune clé, aucun `.htpasswd` ne doit y entrer.

## 1. DNS — à faire à la main

Le MCP Hostinger n'expose que des routes VPS, aucune route DNS. L'enregistrement se crée donc
dans le **hPanel Hostinger**, zone `qalam-software.fr` :

```
quran    A    72.60.132.58
```

Vérifier avant de continuer :

```bash
nslookup quran.qalam-software.fr 8.8.8.8
```

> À noter : `recruit.qalam-software.fr` a un vhost nginx sur ce serveur mais **ne résout pas**.
> Son enregistrement A n'a jamais été créé. Autant traiter les deux en même temps.

## 2. Mot de passe navigateur, commun aux sous-domaines Qalam

Un seul fichier partagé par tous les sous-domaines protégés, pour n'avoir qu'un mot de passe à
retenir et à faire tourner :

```bash
# Première création (installe apache2-utils si absent)
htpasswd -c /etc/nginx/.htpasswd-qalam qalam

# Sous-domaines suivants : réutiliser le même fichier, ne pas repasser -c
# (-c écrase le fichier existant)
```

Consigner ensuite le mot de passe **hors dépôt** : dans le poste de pilotage
`Central management for Claude`, qui n'est pas versionné.

## 3. Envoi du code et construction

```bash
ssh root@72.60.132.58
mkdir -p /opt/quranllm && cd /opt/quranllm
git clone https://github.com/Mekouar-Ayoub/QuranLLM.git .
git lfs pull          # indispensable : la base ChromaDB est en LFS

export DOCKER_API_VERSION=1.41
docker compose build          # long : PyTorch CPU, compter 10 à 15 minutes
docker compose up -d
docker compose logs -f --tail 50
```

Vérifier que le service répond localement avant de brancher nginx :

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8510/_stcore/health   # attendu : 200
```

## 4. nginx et certificat

```bash
cp deploy/nginx-quran.qalam-software.fr.conf /etc/nginx/sites-available/quran.qalam-software.fr
ln -s /etc/nginx/sites-available/quran.qalam-software.fr /etc/nginx/sites-enabled/
nginx -t && systemctl reload nginx
certbot --nginx -d quran.qalam-software.fr
```

## 5. Ollama — voir [OLLAMA-TUNNEL.md](OLLAMA-TUNNEL.md)

Sept pages sur huit fonctionnent sans Ollama. Seule la page **« réflexion »** en dépend, et
elle se dégrade proprement lorsque le tunnel est fermé.

## Retour arrière

```bash
cd /opt/quranllm && docker compose down
rm /etc/nginx/sites-enabled/quran.qalam-software.fr && nginx -t && systemctl reload nginx
```

Rien d'autre n'est touché : le conteneur ne partage ni base ni volume avec les autres
applications de la machine.
