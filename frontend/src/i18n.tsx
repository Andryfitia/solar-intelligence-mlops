import type { Recommendation } from "./types";
import {
  createContext,
  useContext,
  useState,
  useEffect,
  useMemo,
  type ReactNode,
} from "react";
import type { Summary } from "./types";
const french = {
  Language: "Langue",
  "Energy overview": "Bilan énergétique",
  "Models & monitoring": "Modèles et suivi",
  "MLOps pipeline": "Pipeline MLOps",
  Workspace: "Espace de travail",
  "API reference": "Référence de l’API",
  Appearance: "Apparence",
  "Toggle color theme": "Changer de thème",
  "Switch theme": "Changer de thème",
  Calculating: "Calcul en cours",
  "Model ready": "Modèle prêt",
  Offline: "Hors ligne",
  "Some model data could not load.":
    "Certaines données du modèle sont indisponibles.",
  Retry: "Réessayer",
  Saved: "Enregistré",
  "Export CSV": "Exporter en CSV",
  "Edit scenario": "Modifier le scénario",
  "Preparing your 24-hour forecast…": "Préparation de vos prévisions sur 24 h…",
  "OpenAPI schema ↗": "Schéma OpenAPI ↗",
  Theme: "Thème",
  Palette: "Palette",
  Light: "Clair",
  Dark: "Sombre",
  Mono: "Monochrome",
  Pastel: "Pastel",
  Ocean: "Océan",
  Sage: "Sauge",
  Details: "Détails",
  Close: "Fermer",
  Household: "Foyer",
  School: "École",
  "Small business": "Petite entreprise",
  "Community facility": "Centre communautaire",
  "24 hours · No grid backup": "24 h · Hors réseau",
  Reset: "Réinitialiser",
  Location: "Ville",
  "Demand profile": "Profil de consommation",
  "Forecast date (local)": "Date locale de prévision",
  "Weather scenario": "Scénario météo",
  "Typical conditions": "Conditions habituelles",
  "Live weather forecast": "Prévisions météo en direct",
  "Clear sky": "Ciel dégagé",
  "Heavy cloud": "Ciel très couvert",
  "PV capacity": "Puissance solaire",
  "Daily demand": "Besoin journalier",
  "Battery capacity": "Capacité de la batterie",
  "Initial battery charge": "Charge initiale",
  "Battery reserve": "Réserve de la batterie",
  "Max charge rate": "Puissance de charge max.",
  "Max discharge rate": "Puissance de décharge max.",
  "One-way efficiency": "Rendement par sens",
  "Advanced settings": "Paramètres avancés",
  "Hide advanced settings": "Masquer les paramètres avancés",
  "Calculating...": "Calcul en cours…",
  "Run forecast": "Lancer la prévision",
  "Solar production": "Production solaire",
  "Energy demand": "Consommation",
  "Final charge": "Charge finale",
  "No battery installed": "Sans batterie",
  "Peak sun hours": "Heures de plein soleil",
  "Energy coverage": "Couverture des besoins",
  "Fully covered": "Besoins couverts",
  "Direct solar": "Solaire direct",
  "From battery": "Énergie de la batterie",
  "Unserved demand": "Besoin non couvert",
  "Unused solar": "Surplus solaire inutilisé",
  "Storage losses": "Pertes de stockage",
  Recommendations: "Recommandations",
  "Forecast inputs": "Paramètres de prévision",
  "Initial charge": "Charge initiale",
  Reserve: "Réserve",
  Energy: "Énergie",
  Battery: "Batterie",
  Solar: "Solaire",
  Demand: "Besoin",
  Unserved: "Non couvert",
  Charge: "Charge",
  "Chart view": "Vue du graphique",
  "Battery charge": "Charge de la batterie",
  "Production & demand": "Production et consommation",
  "of demand served": "des besoins couverts",
  "Demand coverage": "Couverture des besoins",
  "HELD-OUT TEST": "TEST INDÉPENDANT",
  "Validation candidate": "Modèle en validation",
  "Hourly mean baseline (test)": "Référence horaire (test)",
  "VERSIONED MODEL": "MODÈLE VERSIONNÉ",
  "Compare test scores, training data and seasonal drift.":
    "Comparez les résultats des tests, les données d’entraînement et la dérive saisonnière.",
  "API documentation": "Documentation de l’API",
  "MODEL VERSION": "VERSION DU MODÈLE",
  "Solar generation": "Production solaire",
  "Demand distribution": "Répartition de la demande",
  "Model report is unavailable.": "Le rapport du modèle est indisponible.",
  "BACKTEST MONITORING": "SUIVI HISTORIQUE",
  "Weather drift by PSI": "Dérive météo selon le PSI",
  Training: "Entraînement",
  "DVC checks the ERA5 archive and builds features. MLflow records the Ridge and boosting experiments.":
    "DVC vérifie l’archive ERA5 et prépare les variables. MLflow enregistre les essais de régression Ridge et de boosting.",
  "Training code": "Code d’entraînement",
  "Inference API": "API d’inférence",
  "FastAPI loads the reviewed model bundle and returns 24 hourly estimates plus a battery simulation.":
    "FastAPI charge les modèles validés et renvoie 24 estimations horaires avec une simulation de la batterie.",
  "Continuous integration": "Intégration continue",
  "GitHub Actions reproduces training, checks the energy balance and runs API tests.":
    "GitHub Actions reproduit l’entraînement, vérifie le bilan énergétique et teste l’API.",
  "Workflow runs": "Historique des exécutions",
  "Container build": "Création du conteneur",
  "Docker builds React and packages the Python service. CI checks the dashboard, health and demo endpoints.":
    "Docker compile l’interface React et intègre le service Python. La CI teste l’interface, l’état du service et la démonstration.",
  Dockerfile: "Dockerfile",
  Deployment: "Déploiement",
  "Render builds the API from GitHub. After CI passes on main, Actions publishes the dashboard to Spaces.":
    "Render déploie l’API depuis GitHub. Une fois les tests réussis sur main, GitHub Actions publie l’interface sur Spaces.",
  "Hugging Face Space": "Espace Hugging Face",
  "Offline monitoring": "Suivi hors ligne",
  "PSI and Evidently compare historical weather distributions. Seasonal shifts need review before retraining.":
    "Le PSI et Evidently comparent les distributions météo historiques. Il faut examiner les écarts saisonniers avant tout réentraînement.",
  "PSI report": "Rapport PSI",
  "REPRODUCIBLE WORKFLOW": "PROCESSUS REPRODUCTIBLE",
  "From the ERA5 archive to a 24-hour forecast.":
    "De l’archive ERA5 à une prévision sur 24 heures.",
  "View architecture": "Voir l’architecture",
  STAGE: "ÉTAPE",
  "Reproduce locally": "Reproduire en local",
  "DVC records dependencies and output hashes. The committed model bundle is loaded by the API.":
    "DVC enregistre les dépendances et les empreintes des résultats. L’API charge les modèles versionnés dans Git.",
  "Historical monthly/hourly climatology":
    "Moyennes météo historiques par mois et par heure",
  "Open-Meteo live weather forecast": "Prévisions en direct d’Open-Meteo",
  "Clear-sky sensitivity scenario (modified climatology)":
    "Scénario de ciel dégagé (moyennes météo ajustées)",
  "Heavy-cloud sensitivity scenario (modified climatology)":
    "Scénario de ciel très couvert (moyennes météo ajustées)",
  "Live weather was unavailable for this date. Historical typical conditions are shown instead.":
    "Les prévisions météo en direct sont indisponibles pour cette date. La simulation utilise les moyennes historiques.",
  "Scenario estimate with simulated targets; no measured consumption or PV production. Shortage risk describes modeled unserved energy, not a probability.":
    "Ce scénario repose sur des données simulées, sans relevés de consommation ni de production solaire. Le risque de déficit correspond à l’énergie non fournie dans la simulation, sans indiquer de probabilité.",
  "Compare battery capacity": "Comparer les capacités de stockage",
  "Plan for unserved energy": "Anticiper le déficit énergétique",
  "Shift flexible loads": "Décaler les usages flexibles",
  "Demand covered in this scenario": "Besoins couverts dans ce scénario",
  "Use available solar surplus": "Utiliser le surplus solaire",
  "Battery reserve is low": "Réserve de batterie faible",
  "Compare weather scenarios": "Comparer les scénarios météo",
  "kWh per kWp per hour": "kWh par kWc et par heure",
  "fraction of daily energy": "Part de l’énergie quotidienne",
  "Open-Meteo Historical Weather API": "API météo historique d’Open-Meteo",
  "Simulated PV production and normalized demand profiles, conditioned on archived weather.":
    "Production solaire simulée et profils de consommation normalisés à partir des archives météo.",
  "Metrics compare models with simulated targets. No real-world predictive accuracy has been established.":
    "Les scores comparent les modèles à des cibles simulées. La précision en conditions réelles reste à vérifier.",
  "Population Stability Index (decile bins)":
    "Indice de stabilité de population (PSI, par déciles)",
  "Training weather": "Météo d’entraînement",
  "Held-out test weather (seasonal backtest)":
    "Météo de test (comparaison saisonnière)",
  "Thresholds 0.10 and 0.25 are heuristic. Seasonal change is expected; inspect drift before deciding on retraining.":
    "Les seuils de 0,10 et 0,25 sont indicatifs. Examinez les variations saisonnières avant de décider d’un réentraînement.",
  stable: "stable",
  watch: "à surveiller",
  high: "élevé",
  "Solar radiation": "Rayonnement solaire",
  "Cloud cover": "Couverture nuageuse",
  "Temperature at 2 m": "Température à 2 m",
  "Wind speed at 10 m": "Vent à 10 m",
  "Please check the scenario values and date.":
    "Vérifiez les valeurs et la date du scénario.",
  "Forecast unavailable. Check your connection and try again.":
    "Prévision indisponible. Vérifiez votre connexion et réessayez.",
  "Enter a valid value.": "Saisissez une valeur valide.",
  "Use a date between 2024 and 2100.":
    "Choisissez une date entre 2024 et 2100.",
  "Solar Intelligence": "Prévisions solaires",
  "HELIO solar intelligence and energy planning for Madagascar.":
    "HELIO, prévisions solaires et planification énergétique à Madagascar.",
} as const;
export type Message = keyof typeof french;
type Language = "en" | "fr";
function initialLanguage(): Language {
  const saved = localStorage.getItem("helio-language");
  if (saved === "en" || saved === "fr") return saved;
  return navigator.language.toLowerCase().startsWith("fr") ? "fr" : "en";
}
function translations(lang: Language) {
  const fr = lang === "fr",
    locale = fr ? "fr-FR" : "en-GB";
  const t = (key: Message): string => (fr ? french[key] : key);
  // Values supplied by the REST service can include new labels.
  const fromApi = (s: string) =>
    Object.hasOwn(french, s) ? t(s as Message) : s;
  const formats = new Map<number, Intl.NumberFormat>();
  function number(value: number, digits = -1) {
    if (!formats.has(digits))
      formats.set(
        digits,
        new Intl.NumberFormat(
          locale,
          digits < 0
            ? { maximumFractionDigits: 6 }
            : { minimumFractionDigits: digits, maximumFractionDigits: digits },
        ),
      );
    return formats.get(digits)!.format(value);
  }
  const date = (iso: string, weekday = false) =>
    new Intl.DateTimeFormat(locale, {
      day: "numeric",
      month: "short",
      year: "numeric",
      timeZone: "UTC",
      weekday: weekday ? "short" : undefined,
    }).format(new Date(iso + "T12:00:00Z"));
  const profile = (id: string) =>
    ({
      household: t("Household"),
      school: t("School"),
      business: t("Small business"),
      community: t("Community facility"),
    })[id] ?? id;
  const weather = (id: string) =>
    ({
      temperature_2m: t("Temperature at 2 m"),
      wind_speed_10m: t("Wind speed at 10 m"),
      cloud_cover: t("Cloud cover"),
      shortwave_radiation: t("Solar radiation"),
    })[id] ?? id;
  const unit = (u: string) => (fr && u === "kWp" ? "kWc" : u);
  function energy(kwh: number) {
    if (kwh > 0 && kwh < 0.001) return "<1 Wh";
    if (kwh > 0 && kwh < 0.1) return number(kwh * 1000, 1) + " Wh";
    return number(kwh, 3) + " kWh";
  }
  function recommendation(r: Recommendation, s: Summary) {
    if (!fr) return r.detail;
    switch (r.title) {
      case "Compare battery capacity": {
        if (!r.storage) return r.detail;
        const b = r.storage;
        return `À consommation inchangée, une batterie de ${number(b.capacity_kwh, 1)} kWh chargée à ${number(b.initial_soc_pct, 2)} % au départ réduit le déficit simulé de ${energy(b.avoided_kwh)}. Déficit restant de ${energy(b.remaining_kwh)}. L’énergie initiale par rapport à la réserve reste constante.`;
      }
      case "Plan for unserved energy":
        return `La simulation indique un déficit de ${energy(s.unmet_kwh)} sur ${s.shortage_hours} h. Réduisez les usages non essentiels ou prévoyez une source de secours.`;
      case "Shift flexible loads":
        if (!r.shift) return "Décalez les usages flexibles vers les heures de surplus solaire.";
        return `Si possible, déplacez jusqu’à ${energy(r.shift.kwh)} de ${r.shift.from_hour} h à ${r.shift.to_hour} h, quand le surplus solaire est maximal (heure de Madagascar).`;
      case "Demand covered in this scenario":
        return "Dans cette simulation, les panneaux et la batterie couvrent les besoins de la journée. Les conditions réelles peuvent varier.";
      case "Use available solar surplus":
        return `Environ ${number(s.curtailed_kwh, 1)} kWh restent inutilisés. Privilégiez les heures de production solaire pour les usages flexibles avant d’augmenter la capacité de stockage.`;
      case "Battery reserve is low":
        return "En fin de journée, la batterie approche de sa réserve minimale. Privilégiez les usages essentiels et comparez les effets d’une demande réduite ou d’une capacité de stockage accrue.";
      case "Compare weather scenarios":
        return "Comparez un ciel couvert et un ciel dégagé pour mesurer l’effet de la météo. Ces prévisions issues de simulations servent à la planification et à l’apprentissage.";
      default:
        return fromApi(r.detail);
    }
  }
  return {
    lang,
    fr,
    locale,
    t,
    fromApi,
    number,
    date,
    profile,
    weather,
    unit,
    energy,
    recommendation,
  };
}
const Context = createContext<
  (ReturnType<typeof translations> & { setLang: (l: Language) => void }) | null
>(null);
export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState(initialLanguage);
  const value = useMemo(() => ({ ...translations(lang), setLang }), [lang]);
  useEffect(() => {
    localStorage.setItem("helio-language", lang);
    document.documentElement.lang = lang;
    document.title = "HELIO | " + value.t("Solar Intelligence");
    document
      .querySelector('meta[name="description"]')
      ?.setAttribute(
        "content",
        value.t("HELIO solar intelligence and energy planning for Madagascar."),
      );
  }, [lang, value]);
  return <Context.Provider value={value}>{children}</Context.Provider>;
}
export function useLanguage() {
  const value = useContext(Context);
  if (!value) throw new Error("Missing LanguageProvider");
  return value;
}
