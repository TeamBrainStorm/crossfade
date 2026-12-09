#!/usr/bin/env python3
"""Builds controllers.html, the supported-controllers page, from
data/controllers.json.

data/controllers.json is written by the app's mapping tool, from the
mapping files themselves:

    cargo run -p crossfade-control --example list_mappings -- --json > data/controllers.json

Then:  python3 tools/build_controllers.py
"""

import html
import json
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE = "0.4.3.1"
# The last release that changed mappings (0.4.3.1 changed none).
IMPROVED_IN = "0.3.0"

# Mapping files new in NEW_IN.
NEW_IN = "0.4.0.2"
NEW_FILES = {
    "denon-dn-hc1000s.toml",
    "denon-dn-hc4500.toml",
    "denon-dn-hd2500.toml",
    "denon-dn-mc6000.toml",
    "denon-dn-s1200.toml",
    "denon-dn-s3700.toml",
    "denon-dn-sc2000.toml",
    "denon-dn-x1600.toml",
    "denon-dn-x1700.toml",
    "denon-dn-x600.toml",
    "denon-lc6000.toml",
    "denon-mc2000.toml",
    "denon-mc3000.toml",
    "denon-mc7000.toml",
    "denon-sc2900.toml",
    "denon-sc3900.toml",
    "hercules-dj-4set.toml",
    "hercules-dj-console-4-mx.toml",
    "hercules-dj-console-mk2.toml",
    "hercules-dj-console-mk4.toml",
    "hercules-dj-console-rmx.toml",
    "hercules-dj-console-rmx2.toml",
    "hercules-dj-control-mp3.toml",
    "hercules-dj-control-mp3-e2.toml",
    "hercules-dj-control-steel.toml",
    "hercules-djcontrol-air.toml",
    "hercules-djcontrol-air-plus.toml",
    "hercules-djcontrol-glow.toml",
    "hercules-djcontrol-instinct.toml",
    "hercules-djcontrol-instinct-p8.toml",
    "hercules-djcontrol-jogvision.toml",
    "hercules-djcontrol-mp3-le.toml",
    "hercules-djcontrol-wave.toml",
    "hercules-p32-dj.toml",
    "hercules-universal-dj.toml",
    "pioneer-djm-5000.toml",
    "pioneer-djm-900nxs2.toml",
    "pioneer-djm-s3.toml",
    "pioneer-mep-7000.toml",
    "pioneer-rmx-1000.toml",
    "pioneer-svm-1000.toml",
    "rane-sixty-eight.toml",
    "rane-sixty-one.toml",
    "rane-ttm57mkii.toml",
}

# Mapping files already in 0.1.0; every other file arrived in 0.2.0 (or NEW_IN).
SINCE_0_1 = {
    "allen-heath-xone-96.toml", "allen-heath-xone-k1.toml", "allen-heath-xone-k2.toml",
    "allen-heath-xone-k3.toml", "allen-heath-xone-px5.toml", "denon-mc4000.toml",
    "denon-mc6000mk2.toml", "denon-mcx8000.toml", "hercules-djcontrol-compact.toml",
    "hercules-djcontrol-inpulse-200.toml", "hercules-djcontrol-inpulse-300.toml",
    "hercules-djcontrol-inpulse-500.toml", "hercules-djcontrol-starlight.toml",
    "pioneer-ddj-1000.toml", "pioneer-ddj-200.toml", "pioneer-ddj-400.toml",
    "pioneer-ddj-800.toml", "pioneer-ddj-flx10.toml", "pioneer-ddj-flx4.toml",
    "pioneer-ddj-flx6.toml", "pioneer-ddj-grv6.toml", "pioneer-ddj-rev1.toml",
    "pioneer-ddj-rev5.toml", "pioneer-ddj-rev7.toml", "pioneer-ddj-sb2.toml",
    "pioneer-ddj-sb3.toml", "pioneer-ddj-sx3.toml", "pioneer-djm-250mk2.toml",
    "pioneer-djm-450.toml", "pioneer-djm-750mk2.toml", "reloop-beatmix-4.toml",
    "reloop-mixon-4.toml",
}
# Improved in IMPROVED_IN: what changed, shown in the Notes column.
IMPROVED = {
    "alphatheta-cdj-1500x.toml": "VINYL / JOG MODE now per deck.",
    "alphatheta-cdj-3000x.toml": "VINYL / JOG MODE now per deck.",
    "alphatheta-euphonia.toml": "TALKOVER position mapped.",
    "alphatheta-omnis-duo.toml": "VINYL / JOG MODE now per deck.",
    "denon-mc6000mk2.toml": "Sound card set up automatically (master and headphones).",
    "hercules-djcontrol-inpulse-300.toml": "Sound card set up automatically (master and headphones).",
    "pioneer-cdj-2000.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-2000nxs.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-2000nxs2.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-3000.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-350.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-400.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-850.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-900.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-900nxs.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-cdj-tour1.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-ddj-1000srt.toml": "MIC switch mapped. VINYL / JOG MODE now per deck.",
    "pioneer-ddj-ergo.toml": "Sound card set up automatically (master and headphones).",
    "pioneer-ddj-flx10.toml": "Sound card set up automatically (master and headphones, timecode inputs).",
    "pioneer-ddj-flx2.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-ddj-flx4.toml": "Sound card set up automatically (master and headphones).",
    "pioneer-ddj-rev7.toml": "Sound card set up automatically (external-mixer outputs, timecode inputs).",
    "pioneer-ddj-rr.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-ddj-rx.toml": "Fader start mapped. VINYL / JOG MODE now per deck.",
    "pioneer-ddj-rz.toml": "Sound card set up automatically (master and headphones, external-mixer outputs, timecode inputs). MIC switch mapped. Fader start mapped. VINYL / JOG MODE now per deck.",
    "pioneer-ddj-rzx.toml": "Sound card set up automatically (master and headphones, external-mixer outputs, timecode inputs). MIC switch mapped. Fader start mapped. VINYL / JOG MODE now per deck.",
    "pioneer-ddj-s1.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-ddj-sb.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-ddj-sr.toml": "Fader start mapped.",
    "pioneer-ddj-sx.toml": "Fader start mapped.",
    "pioneer-ddj-sx2.toml": "Fader start mapped.",
    "pioneer-ddj-sz.toml": "MIC switch mapped.",
    "pioneer-ddj-sz2.toml": "Sound card set up automatically (timecode inputs). MIC switch mapped.",
    "pioneer-djm-s11.toml": "Fader start mapped.",
    "pioneer-djm-s5.toml": "Fader start mapped.",
    "pioneer-djm-s7.toml": "Fader start mapped.",
    "pioneer-djm-s9.toml": "Fader start mapped.",
    "pioneer-djm-v10.toml": "TALKOVER position mapped.",
    "pioneer-opus-quad.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-1000.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-1000mk2.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-700.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-aero.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-an.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-az.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-r1.toml": "Sound card set up automatically (master and headphones). VINYL / JOG MODE now per deck. Deck select buttons and deck LEDs. Each TEMPO RANGE button picks its own range.",
    "pioneer-xdj-rr.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-rx.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-rx2.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-rx3.toml": "VINYL / JOG MODE now per deck.",
    "pioneer-xdj-xz.toml": "VINYL / JOG MODE now per deck.",
}

PLAYER = "Set the player to MIDI control mode and give each player its own MIDI channel: channel 1–4 drives deck 1–4."
TOGGLE = "Keep the mixer's MIDI button type at TOGGLE (the factory setting)."

# What a user should know before buying in, per model.
NOTES = {
    "Pioneer DJ DDJ-REV7": "Motorised platters not mapped: Pioneer doesn't publish their rotation count.",
    "Pioneer DJ DDJ-S1": "14-bit jog wheels supported. The shift-layer jog messages aren't mapped.",
    "Pioneer DJ DDJ-SP1": "Add-on: pads, loops, FX and sampler. No transport or jog.",
    "Pioneer DJ DDJ-XP1": "Add-on: pads, loops and FX. No transport or jog.",
    "Pioneer DJ DDJ-XP2": "Add-on: pads, loops and FX. No transport or jog.",
    "Pioneer DJ DDJ-SR2": "Needle search not mapped: the list gives it no position range.",
    "Pioneer DJ DDJ-SZ2": "Master and booth levels not mapped: the list gives them the same message as STOP TIME.",
    "Pioneer DJ DDJ-RZX": "The three screens show rekordbox video and can't be driven.",
    "Pioneer DJ DDJ-ERGO": "Covers the DDJ-ERGO-V, -K and Limited.",
    "Pioneer DJ CDJ-350": PLAYER,
    "Pioneer DJ CDJ-400": PLAYER,
    "Pioneer DJ CDJ-850": PLAYER,
    "Pioneer DJ CDJ-900": PLAYER,
    "Pioneer DJ CDJ-900NXS": PLAYER,
    "Pioneer DJ CDJ-2000": PLAYER,
    "Pioneer DJ CDJ-2000NXS": PLAYER,
    "Pioneer DJ CDJ-2000NXS2": PLAYER,
    "Pioneer DJ CDJ-TOUR1": PLAYER,
    "Pioneer DJ CDJ-3000": PLAYER,
    "AlphaTheta CDJ-3000X": PLAYER,
    "AlphaTheta CDJ-1500X": PLAYER,
    "Pioneer DJ XDJ-1000": PLAYER,
    "Pioneer DJ XDJ-1000MK2": PLAYER,
    "Pioneer DJ XDJ-700": PLAYER,
    "Pioneer DJ XDJ-RX": "Hot cues 5–8 and the pad-mode buttons aren't mapped: Pioneer's list contradicts itself there.",
    "Pioneer DJ XDJ-AZ": "Pioneer's list gives the channel faders upside down; mapped as printed and flagged.",
    "Pioneer DJ XDJ-AERO": "On Windows its MIDI port may have a generic name: pick the mapping in the Controllers window.",
    "Pioneer DJ XDJ-R1": "Set MIXER MODE to PC to use Crossfade's mixer.",
    "Pioneer DJ DJM-A9": TOGGLE + " Channel 2's fader isn't mapped: Pioneer's list misprints it.",
    "AlphaTheta DJM-A7": TOGGLE,
    "Pioneer DJ DJM-V10": TOGGLE + " Channels 5 and 6 aren't mapped (Crossfade has four decks).",
    "Pioneer DJ DJM-TOUR1": TOGGLE,
    "Pioneer DJ DJM-900NXS": TOGGLE + " Fader start is mapped.",
    "Pioneer DJ DJM-900SRT": TOGGLE + " Fader start is mapped.",
    "Pioneer DJ DJM-850": TOGGLE + " Fader start is mapped.",
    "Pioneer DJ DJM-750": TOGGLE + " Fader start on channels 2 and 3.",
    "Pioneer DJ DJM-2000": TOGGLE,
    "Pioneer DJ DJM-2000NXS": TOGGLE,
    "Pioneer DJ DJM-750MK2": TOGGLE,
    "Pioneer DJ DJM-450": TOGGLE,
    "Pioneer DJ DJM-250MK2": TOGGLE,
    "Pioneer DJ DJM-S5": "Performance pads not mapped: the list doesn't say which notes each pad mode sends.",
    "Pioneer DJ DJM-S11": "Pads, FX, browsing and both decks' samplers. The touch screen's deck 3/4 page is mapped too.",
    "Pioneer DJ PLX-CRSS12": "Pads and buttons. The platter isn't in the MIDI list: use timecode vinyl.",
    "AlphaTheta RMX-IGNITE": "Sampler triggers, TAP and two parameter knobs. Not its effect selectors.",
    "AlphaTheta euphonia": "Rotary volume knobs drive the channel levels.",
    "Rane ONE": "Rane publishes no MIDI list. Built from a published capture of a real unit. The platters drive the decks; START/STOP runs the motors.",
    "Rane MP2014": "Turn MIDI on in the Rane Control Panel first; it's off by default.",
    "Rane MP2015": "Turn MIDI on in the Rane Control Panel first; it's off by default.",
    "Allen & Heath Xone:K1": "A generic controller: the layout is Crossfade's choice.",
    "Allen & Heath Xone:K2": "A generic controller: the layout is Crossfade's choice.",
    "Allen & Heath Xone:K3": "A generic controller: the layout is Crossfade's choice.",
    "Denon DJ MC6000MK2": "No LEDs: its LED protocol doesn't fit Crossfade's format yet.",
    "Hercules DJControl Starlight": "No MIDI list is published; built from Hercules' own software mappings.",
    "Denon DJ MC7000": "Built from Denon's own Traktor mapping (Denon publishes no MIDI list).",
    "Denon DJ MC3000": "Built from Denon's own Traktor mapping. No LEDs: its LED protocol doesn't fit Crossfade's format yet.",
    "Denon DJ MC2000": "No LEDs: its LED protocol doesn't fit Crossfade's format yet.",
    "Denon DJ DN-MC6000": "The original MC6000. No LEDs: its LED protocol doesn't fit Crossfade's format yet.",
    "Denon DJ LC6000 PRIME": "One deck per unit, on MIDI channel 1.",
    "Denon DJ DN-HC1000S": "Add-on: hot cues, loops and library. No transport.",
    "Denon DJ SC2900 (Hybrid MIDI mode)": "Hybrid mode: play and the platter travel as timecode audio, so use it with timecode; buttons come over MIDI.",
    "Denon DJ SC3900 (Hybrid MIDI mode)": "Hybrid mode: play and the platter travel as timecode audio, so use it with timecode; buttons come over MIDI.",
    "Denon DJ DN-S3700": "Set each unit to its own MIDI channel 1–4. The motorised platter isn't mapped; the wheel bends the tempo.",
    "Denon DJ DN-S1200": "Set each unit to its own MIDI channel 1–4. No LEDs.",
    "Hercules DJControl AIR": "Hercules' only file for it is a Traktor mapping; what each control does was inferred from it.",
    "Hercules DJControl Glow": "Built from Hercules' VirtualDJ mapping alone.",
    "Rane Sixty-One": "The mixer only: it has no software buttons.",
    "Rane TTM57mkII": "Deck 2 cue pads 5–8 aren't mapped: Rane's chart stops at 4.",
    "Pioneer DJ DJM-900NXS2": TOGGLE,
    "Pioneer DJ DJM-S3": TOGGLE,
    "Pioneer DJ MEP-7000": "Controller A drives deck 1 and controller B deck 2.",
    "Pioneer DJ RMX-1000": "TAP, the four X-PAD sounds as sampler 1–4 and the X-PAD level.",
}

NOT_SUPPORTED = [
    ("Pioneer DJ", [
        ("DJM-V10-LF", "Pioneer doesn't say whether it uses the DJM-V10 list. The DJM-V10 mapping may work: assign it in the Controllers window."),
        ("DJM-V5", "No MIDI list published."),
        ("DDJ-T1", "Traktor drives it over HID, and its messages aren't published."),
        ("RMX-500, SEP-C1, SLAB", "No usable MIDI list found."),
        ("DJM-800, DJM-909, DJM-1000 and older", "MIDI over a DIN cable only, not USB."),
    ]),
    ("Rane", [
        ("ONE MKII, Four, Performer, System One", "Rane publishes no MIDI list, and published captures don't cover the transport."),
        ("Twelve, Twelve MKII", "No MIDI list. Their START/STOP reports a state the format can't follow yet."),
        ("Seventy, Seventy-Two, Seventy-Two MKII", "No MIDI list, and no capture of the mixer section."),
    ]),
    ("Denon DJ", [
        ("SC5000, SC6000, Prime 4, Prime 2, Prime GO, SC Live", "Denon publishes no MIDI list for its Engine DJ hardware."),
        ("X1800, X1850", "Their guides cover MIDI clock only, not controls."),
        ("DN-HC5000", "HID only, with no public specification."),
    ]),
    ("Hercules", [
        ("DJControl Inpulse T7, Inpulse 200 MK2, Inpulse 300 MK2, Mix, Mix Ultra", "Hercules publishes no MIDI list or mapping file for them."),
    ]),
]


def kind_of(d):
    n = d["name"]
    if re.search(r"CDJ-|XDJ-1000|XDJ-700", n):
        return "player"
    if re.search(r"XDJ-|OPUS-QUAD|OMNIS-DUO", n):
        return "aio"
    if "PLX-" in n or "RMX-" in n:
        return "other"
    if re.search(r"DN-S1200|DN-S3700|SC2900|SC3900", n):
        return "player"
    if re.search(r"DDJ-(SP1|XP1|XP2)", n):
        return "addon"
    if d["kind"] == "mixer":
        return "mixer"
    return "controller"


KIND_LABEL = OrderedDict([
    ("controller", "Controllers"),
    ("addon", "Add-on controllers"),
    ("player", "Players"),
    ("aio", "All-in-one systems"),
    ("mixer", "Mixers"),
    ("other", "Turntables and effectors"),
])
KIND_ONE = {
    "controller": "Controller", "addon": "Add-on", "player": "Player",
    "aio": "All-in-one", "mixer": "Mixer", "other": "Turntable" ,
}

BRANDS = OrderedDict([
    ("pioneer", ("Pioneer DJ and AlphaTheta", {"Pioneer DJ", "AlphaTheta"})),
    ("rane", ("Rane", {"Rane"})),
    ("ah", ("Allen & Heath", {"Allen & Heath"})),
    ("denon", ("Denon DJ", {"Denon DJ"})),
    ("hercules", ("Hercules", {"Hercules"})),
    ("reloop", ("Reloop", {"Reloop"})),
])


def model(d):
    """Model name without the brand."""
    v = d["vendor"]
    n = d["name"]
    return n[len(v) + 1:] if v and n.startswith(v + " ") else n


def first_url(text):
    m = re.search(r"https?://[^\s,;\"')]+", text)
    return m.group(0).rstrip(".") if m else None


def features(d):
    f = d["features"]
    out = []
    if f["transport"]:
        out.append("Transport")
    if f["platter"]:
        out.append("Platters")
    elif f["jog"]:
        out.append("Jog")
    if f["hotcues"]:
        out.append("Hot cues")
    if f["pads"]:
        out.append("Pad modes")
    if f["sampler"]:
        out.append("Sampler")
    if f["fx"]:
        out.append("FX")
    if f["stems"]:
        out.append("Stems")
    if f["mixer"]:
        out.append("Mixer")
    if f["needle"]:
        out.append("Needle search")
    if f["fader_start"]:
        out.append("Fader start")
    if f["leds"]:
        out.append("LEDs")
    if d["displays"]:
        out.append("Displays")
    if d["audio"]:
        out.append("Sound card")
    return out


def esc(s):
    return html.escape(s, quote=True)


def row(d):
    k = kind_of(d)
    file = d["file"]
    if file in NEW_FILES:
        avail = f'<span class="chip st-new">New in {NEW_IN}</span>'
        avail_key = "new"
    else:
        since = "0.1.0" if file in SINCE_0_1 else "0.2.0"
        avail = f'<span class="chip st-old">Since {since}</span>'
        avail_key = "old"
    if file in IMPROVED:
        avail += f' <span class="chip st-new">Improved in {IMPROVED_IN}</span>'
        avail_key = "new"
    url = first_url(d["source"])
    if d["tier"] == "community":
        src_label = "Published capture" if d["vendor"] == "Rane" else "Inferred"
        src_class = "st-comm"
    else:
        src_label = "Manufacturer spec"
        src_class = "st-doc"
    src = f'<span class="chip {src_class}">{src_label}</span>'
    if url:
        src = (f'<a class="chip {src_class}" href="{esc(url)}" rel="noopener" '
               f'aria-label="{src_label}: the document the {esc(model(d))} mapping was written from">{src_label}</a>')
    decks = d["profile_decks"] or d["decks"]
    if k == "player" or (k == "other" and "PLX" in d["name"]):
        decks_txt = "1"
    elif decks:
        decks_txt = str(decks)
    else:
        decks_txt = "–"
    note = NOTES.get(d["name"], "")
    if file in IMPROVED:
        note = (note + " " if note else "") + IMPROVED[file]
    feats = " · ".join(features(d)) or "Buttons and knobs"
    search = f'{d["name"]} {KIND_ONE[k]}'.lower()
    return (
        f'<tr data-kind="{k}" data-avail="{avail_key}" data-search="{esc(search)}">'
        f'<th scope="row"><span class="m-name">{esc(model(d))}</span><span class="m-kind">{KIND_ONE[k]}</span></th>'
        f'<td class="c-decks mono">{decks_txt}</td>'
        f'<td class="c-feat">{esc(feats)}</td>'
        f'<td class="c-src">{src}</td>'
        f'<td class="c-avail">{avail}</td>'
        f'<td class="c-note">{esc(note)}</td>'
        "</tr>"
    )


TABLE_HEAD = (
    '<thead><tr><th scope="col">Model</th><th scope="col" class="c-decks">Decks</th>'
    '<th scope="col">What works</th><th scope="col">Written from</th>'
    '<th scope="col">Available</th><th scope="col">Notes</th></tr></thead>'
)


def build():
    data = json.loads((ROOT / "data" / "controllers.json").read_text())
    data.sort(key=lambda d: (list(KIND_LABEL).index(kind_of(d)), natural(model(d))))
    total = len(data)
    in_rel = sum(1 for d in data if d["file"] in SINCE_0_1)
    new = sum(1 for d in data if d["file"] in IMPROVED)
    pioneer = sum(1 for d in data if d["vendor"] in ("Pioneer DJ", "AlphaTheta"))
    rane = sum(1 for d in data if d["vendor"] == "Rane")
    new_pr = sum(1 for d in data if d["file"] not in SINCE_0_1)
    added = sum(1 for d in data if d["file"] in NEW_FILES)

    sections = []
    deck_tag = 1
    for key, (title, vendors) in BRANDS.items():
        items = [d for d in data if d["vendor"] in vendors]
        if not items:
            continue
        groups = []
        for kind, label in KIND_LABEL.items():
            rows = [row(d) for d in items if kind_of(d) == kind]
            if not rows:
                continue
            groups.append(
                f'<tbody data-group="{kind}"><tr class="group"><th colspan="6" scope="rowgroup">{label} <span class="count">{len(rows)}</span></th></tr>'
                + "".join(rows) + "</tbody>"
            )
        sections.append(f"""
    <section class="panel brand" id="{key}" aria-labelledby="{key}-title" data-deck="{deck_tag}">
      <h2 class="panel-cap" id="{key}-title"><span class="tag tag-sm" aria-hidden="true">{deck_tag}</span>{esc(title)} <span class="count">{len(items)}</span></h2>
      <div class="tablewrap">
        <table class="ctl-table">
          {TABLE_HEAD}
          {''.join(groups)}
        </table>
      </div>
    </section>""")
        deck_tag = deck_tag % 4 + 1

    unsupported = "".join(
        f'<h3>{esc(brand)}</h3><ul class="unsup">'
        + "".join(f"<li><strong>{esc(m)}</strong><span>{esc(why)}</span></li>" for m, why in items)
        + "</ul>"
        for brand, items in NOT_SUPPORTED
    )

    page = TEMPLATE.format(
        total=total, in_rel=in_rel, new=new, pioneer=pioneer, rane=rane,
        new_pr=new_pr, release=RELEASE, improved_in=IMPROVED_IN, new_in=NEW_IN, added=added,
        sections="".join(sections), unsupported=unsupported,
    )
    (ROOT / "controllers.html").write_text(page)
    print(f"controllers.html: {total} mappings ({new} improved in {IMPROVED_IN}, {in_rel} since 0.1.0)")


def natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


TEMPLATE = """<!doctype html>
<!--
  Supported controllers. GENERATED by tools/build_controllers.py from
  data/controllers.json, which the app's mapping tool writes from the
  mapping files. Edit the generator, not this file.
-->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Supported controllers · Crossfade</title>
  <meta name="description" content="Every DJ controller, player and mixer Crossfade has a mapping for, where each mapping came from and which version has it.">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#2e2e2e">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <script>document.documentElement.classList.add("js");</script>
  <script src="controllers.js" defer></script>
</head>
<body id="top">
  <a class="skip" href="#main">Skip to content</a>

  <header class="topbar">
    <div class="topbar-row">
      <a class="wordmark" href="index.html">Crossfade</a>
      <span class="vsep" aria-hidden="true"></span>
      <nav aria-label="Sections">
        <ul class="segmented">
          <li><a class="seg" href="index.html#download">Download</a></li>
          <li><a class="seg" href="index.html#features">Features</a></li>
          <li><a class="seg" href="controllers.html" aria-current="page">Controllers</a></li>
          <li><a class="seg" href="index.html#install">Install</a></li>
          <li><a class="seg" href="index.html#report">Report a bug</a></li>
        </ul>
      </nav>
      <div class="topbar-right">
        <span class="status"><span class="dot" aria-hidden="true"></span><span><span class="sr-only">Version </span>v{release}</span></span>
      </div>
    </div>
  </header>

  <main id="main" class="window">

    <section class="panel hero ctl-hero" aria-labelledby="ctl-title" data-deck="1">
      <div class="deck-head">
        <div class="hero-id">
          <span class="tag" aria-hidden="true">1</span>
          <div>
            <h1 id="ctl-title">Supported controllers</h1>
            <p class="pitch">Every controller, player and mixer Crossfade has a mapping for. Plug it in and Crossfade recognises it by name.</p>
          </div>
        </div>
        <dl class="readouts" aria-label="At a glance">
          <div><dt>Mapped</dt><dd>{total}</dd></div>
          <div><dt>Pioneer / AlphaTheta</dt><dd>{pioneer}</dd></div>
          <div><dt>Rane</dt><dd>{rane}</dd></div>
          <div><dt>New in {new_in}</dt><dd>{added}</dd></div>
        </dl>
      </div>

      <div class="status-key">
        <div class="key-item"><span class="chip st-new">New in {new_in}</span><p>{added} mappings added in version {new_in}: Denon DJ, Hercules, Rane and Pioneer DJ models whose MIDI numbers their makers have published.</p></div>
        <div class="key-item"><span class="chip st-new">Improved in {improved_in}</span><p>{new} mappings gained something in version {improved_in}: sound-card routing, MIC switches, fader start, per-deck vinyl mode or deck select. The Notes column says what. Every mapping on this page is in the {release} download.</p></div>
        <div class="key-item"><span class="chip st-old">Since 0.2.0</span><p>Added in 0.2.0, mostly Pioneer DJ, AlphaTheta and Rane.</p></div>
        <div class="key-item"><span class="chip st-old">Since 0.1.0</span><p>In Crossfade since the first release.</p></div>
        <div class="key-item"><span class="chip">Sound card</span><p>Listed under “What works” when Crossfade sets up the controller's master, headphone or timecode channels by itself. Untested on the hardware so far: please report if master or headphones come out of the wrong socket.</p></div>
        <div class="key-item"><span class="chip st-doc">Manufacturer spec</span><p>Every MIDI number comes from the manufacturer's own MIDI list, manual or software mapping file. The chip links to the document.</p></div>
        <div class="key-item"><span class="chip st-comm">Published capture</span><p>The manufacturer publishes nothing, so the mapping comes from someone's recording of a real unit. A chip reading Inferred means the manufacturer's only file gives the numbers but not what each control does.</p></div>
      </div>

      <p class="untested"><span class="dot warn" aria-hidden="true"></span><span><strong>None of these mappings has been tried on the real hardware yet.</strong> Each one is checked automatically: every control's messages are played through Crossfade and the decks must play, cue, scratch and mix. Simulated devices have been tested over real MIDI on macOS and Android. Try yours at home before a gig, and <a href="index.html#report">report anything that's wrong</a>.</span></p>
    </section>

    <div class="filters" role="search" aria-label="Find a controller" hidden>
      <label class="sr-only" for="ctl-search">Find a model</label>
      <input id="ctl-search" type="search" placeholder="Find a model, e.g. DDJ-FLX4 or CDJ-3000" autocomplete="off" spellcheck="false">
      <div class="segmented" role="group" aria-label="Type">
        <button type="button" class="seg" data-kind="all" aria-pressed="true">All</button>
        <button type="button" class="seg" data-kind="controller" aria-pressed="false">Controllers</button>
        <button type="button" class="seg" data-kind="player" aria-pressed="false">Players</button>
        <button type="button" class="seg" data-kind="aio" aria-pressed="false">All-in-ones</button>
        <button type="button" class="seg" data-kind="mixer" aria-pressed="false">Mixers</button>
      </div>
      <div class="segmented" role="group" aria-label="Version">
        <button type="button" class="seg" data-avail="all" aria-pressed="true">Any version</button>
        <button type="button" class="seg" data-avail="new" aria-pressed="false">New or improved</button>
      </div>
      <p class="filter-count" id="ctl-count" role="status" aria-live="polite"></p>
    </div>
{sections}

    <section class="panel" id="not-yet" aria-labelledby="not-yet-title">
      <h2 class="panel-cap" id="not-yet-title"><span class="dot warn" aria-hidden="true"></span>Not supported yet</h2>
      <p class="lede">These have no published MIDI list, or one that's incomplete. Each needs a recording from a real unit. Until then, Crossfade's setup wizard can build a mapping as you move each control (Controllers window, <strong>Setup wizard…</strong>).</p>
      {unsupported}
    </section>

    <section class="panel" id="yours" aria-labelledby="yours-title">
      <h2 class="panel-cap" id="yours-title"><span class="tag tag-sm" data-deck="2" aria-hidden="true">2</span>Your controller isn't listed?</h2>
      <ul class="howto">
        <li><strong>Any MIDI controller works.</strong> Open the Controllers window and click <strong>Setup wizard…</strong>: it asks you to move each control and writes the mapping. MIDI learn and the mapping editor handle the rest.</li>
        <li><strong>Got one of the controllers above?</strong> Crossfade can record what your controller sends (<strong>Record capture</strong> in the Controllers window). A capture lets us check a mapping on the real hardware.</li>
        <li><strong>Something wrong?</strong> <a href="index.html#report">Report a bug</a> and name the controller.</li>
      </ul>
    </section>
  </main>

  <footer class="statusbar">
    <div class="statusbar-row">
      <span class="wordmark">Crossfade</span>
      <span class="mono">{release}</span>
      <span>Licensed MIT OR Apache-2.0</span>
      <a href="index.html">Download page</a>
      <p class="legal">Crossfade is an original project, not affiliated with any commercial DJ product. Pioneer DJ, AlphaTheta, rekordbox, Rane, Serato, Traktor, VirtualDJ and the other controller brands named here are trademarks of their owners. The manufacturer documents linked here belong to their publishers.</p>
    </div>
  </footer>
</body>
</html>
"""

if __name__ == "__main__":
    build()
