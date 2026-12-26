"""Study B, planned repeat: remove blinks and other artifacts with independent component analysis, then save 4-second pieces.
study_b.py reads the saved files. The settings come from an earlier stage of the project, before the analysis plan.
Needs three more packages: mne-icalabel 0.9.0, python-picard 0.8.2 and torch 2.13.0.
Usage: python src/clean_blinks.py <ds008496 folder> <output folder> [person]"""
import glob, os, sys, warnings
from pathlib import Path
import numpy as np, mne
from pymatreader import read_mat
import core
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')
LIMIT = {'eye blink': .30, 'muscle artifact': .50, 'heart beat': .50, 'line noise': .50, 'channel noise': .50}


def load(path):
    eeg = read_mat(str(path)); eeg = eeg.get('EEG', eeg); names = list(eeg['chanlocs']['labels']); n, t = int(eeg['nbchan']), int(eeg['pnts'])
    data = np.memmap(Path(path).with_suffix('.fdt'), dtype=np.float32, mode='r', shape=(n, t), order='F'); at = names.index
    raw = mne.io.RawArray(np.asarray(data[[at(c) for c in core.CH14]], float) * 1e-6, mne.create_info(core.CH14, float(eeg['srate']), 'eeg'))
    raw.set_montage(mne.channels.make_standard_montage('standard_1020'), on_missing='ignore')
    raw.info['bads'] = [c for c in core.CH14 if (np.asarray(data[at(f'CQ_{c}')]) >= 4).mean() < .80]    # poor contact
    return raw


def clean(path, out):
    from mne.preprocessing import ICA
    from mne_icalabel import label_components
    raw = load(path); raw.notch_filter(np.arange(50., raw.info['sfreq'] / 2, 50.)); raw.filter(1., 45.)
    if raw.info['bads']: raw.interpolate_bads(reset_bads=True)
    ica = ICA(n_components=13, method='picard', max_iter=500, random_state=97, fit_params=dict(extended=True)); ica.fit(raw)
    lab = label_components(raw, ica, method='iclabel')
    drop = {i for i, (name, p) in enumerate(zip(lab['labels'], lab['y_pred_proba'])) if p > LIMIT.get(name, 2)}
    for ch in ('AF3', 'AF4', 'F7', 'F8'):
        try: drop |= set(ica.find_bads_eog(raw, ch_name=ch, threshold=2.5)[0])
        except Exception: pass
    ica.exclude = sorted(int(i) for i in drop); ica.apply(raw); raw.set_eeg_reference('average')
    ep = mne.make_fixed_length_epochs(raw, duration=4., overlap=2., preload=True); ep.drop_bad(reject=dict(eeg=250e-6))
    sub = os.path.basename(path).split('_')[0]; ep.save(os.path.join(out, f'{sub}_clean-epo.fif'), overwrite=True); print(sub, 'parts removed', len(drop), 'pieces kept', len(ep))


if __name__ == '__main__':
    root, out = sys.argv[1:3]; who = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(root, 'sub-*', 'eeg', '*_eeg.set'))):
        if who in f: clean(f, out)
