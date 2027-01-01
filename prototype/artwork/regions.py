"""Which anatomical structures make up each of the app's 23 groups."""

import json

import cv2
import numpy as np

meta = json.load(open("human-muscle-rig.json"))
nm = {
    s["cell"]: s["id"].removesuffix("_r").removesuffix("_l") for s in meta["structures"]
}


def load(f):
    x = cv2.imread(f"ids-{f}.png", -1).astype(int)
    i = x[..., 2] + 256 * x[..., 1]
    i[x[..., 3] < 128] = -1
    i[(i >= 0) & ~np.isin(i, list(nm) + [511])] = 0
    return i


F = [
    "flexor_carpi_radialis",
    "palmaris_longus",
    "flexor_carpi_ulnaris",
    "flexor_digitorum_superficialis",
    "flexor_digitorum_profundus",
    "pronator_teres",
    "brachioradialis",
    "flexor_pollicis_longus",
]
G = {
    "pectoralis_major": {
        "front": ["pectoralis_major_sternocostal", "pectoralis_major_clavicular"]
    },
    "deltoid.anterior": {"front": ["deltoid_anterior"]},
    "triceps_brachii": {"back": ["triceps_long", "triceps_lateral", "triceps_medial"]},
    "neck": {"front": ["sternocleidomastoid"]},
    "deltoid.lateral": {"front": ["deltoid_lateral"], "back": ["deltoid_lateral"]},
    "deltoid.posterior": {"back": ["deltoid_posterior"]},
    "biceps_brachii": {"front": ["biceps_brachii_long", "biceps_brachii_short"]},
    "forearm.flexors": {"front": F},
    "forearm.extensors": {
        "back": [
            "extensor_digitorum",
            "extensor_carpi_radialis_longus",
            "extensor_carpi_radialis_brevis",
            "extensor_carpi_ulnaris",
            "thumb_extensors",
            "anconeus",
        ]
    },
    "serratus": {"front": ["serratus_anterior"]},
    "rectus_abdominis": {"front": ["rectus_abdominis"]},
    "obliques": {"front": ["external_oblique"], "back": ["external_oblique"]},
    "trapezius": {"back": ["trapezius_upper", "trapezius_middle", "trapezius_lower"]},
    "upper_back": {
        "back": ["infraspinatus", "teres_major", "teres_minor", "rhomboids"]
    },
    "latissimus_dorsi": {"back": ["latissimus_dorsi"]},
    "erectors": {"back": ["thoracolumbar_fascia", "erector_spinae"]},
    "gluteus_maximus": {"back": ["gluteus_maximus"]},
    "abductors": {
        "front": ["tensor_fasciae_latae", "gluteus_medius"],
        "back": ["gluteus_medius", "tensor_fasciae_latae"],
    },
    "adductors": {
        "front": [
            "adductor_longus",
            "adductor_magnus",
            "adductor_brevis",
            "gracilis",
            "pectineus",
        ]
    },
    "quadriceps": {
        "front": [
            "rectus_femoris",
            "vastus_lateralis",
            "vastus_medialis",
            "vastus_intermedius",
        ]
    },
    "hamstrings": {
        "back": [
            "biceps_femoris_long",
            "biceps_femoris_short",
            "semitendinosus",
            "semimembranosus",
        ]
    },
    "tibialis": {"front": ["tibialis_anterior", "extensor_digitorum_longus"]},
    "calves": {"back": ["gastrocnemius_lateral", "gastrocnemius_medial", "soleus"]},
}
cells = lambda names: [c for c, n in nm.items() if n in names]
