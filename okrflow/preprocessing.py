# Built-ins
from pathlib import Path

# Third-party imports
import pandas as pd
import numpy as np
import okrflow.helpers as helpers


# EyeLink .ASC file data handling functions
def parse_asc(asc_path: str | Path, binocular=None) -> pd.DataFrame:
    """
    Parse monocular and binocular `.ASC` eye-tracking data files from EyeLink3.
    Can only handle data from one subject at a time
    Args:
        asc_path: file path for .ASC data file
    Returns:
        pd.DataFrame of each row of ASC data file, classified by data type. 
        Data within each row gets sorted into appropriate columns of DatFrame depending on the row's data type
    """
    eyedata = [] # list of dictionaries
    already_said = False # ensures warning doesn't get spammed during for loop
    
    # Data labels for monocular samples
    monocular_data_labels = np.array([
            "time",
            "xp", "yp", "ps",
            "xv", "yv", # Optional, enabled by -vel switch
            "xr", "yr", # Optional, enabled by -res switch
            "xhr", "yhr", "zhr", # can be disabled with -nht switch
            "xhp", "yhp", "zhp", # can be disabled with -nht switch
            "hisx", "hisy", # can be disabled with -ned switch
            "eihx", "eihy", # can be disabled with -ned switch
            "hisxr", "hisyr", # Optional, enabled by -hr switch
            "eihxr", "eihyr", # Optional, enabled by -hr switch
            "pex", "pey", "pema", "pemi", "pea" # Optional, enabled by -pe switch
        ])
    
    # Data labels for binocular samples
    binocular_data_labels = np.array([
        "time",
        "xpl", "ypl", "psl",
        "xpr", "ypr", "psr",
        "cr_warn",
        "xvl", "yvl", "xvr", "yvr", # Optional, enabled by -vel switch
        "xr", "yr", # Optional, enabled by -res switch
        "mkr_warn",
        "xhr", "yhr", "zhr", # can be disabled with -nht switch
        "xhp", "yhp", "zhp", # can be disabled with -nht switch
        "hisx", "hisy", # can be disabled with -ned switch
        "eihx", "eihy", "eihlx", "eihly", "eihrx", "eihry", "eihcx", "eihcy", # can be disabled with -ned switch
        "hisxr", "hisyr", # Optional, enabled by -hr switch
        "eihxr", "eihyr", # Optional, enabled by -hr switch
        "pelx", "pely", "pelma", "pelmi", "pela", # Optional, enabled by -pe switch
        "perx", "pery", "perma", "permi", "pera" # Optional, enabled by -pe switch
    ])

    # All event data labels for every event type in one array
    event_data_labels = np.array(
        ["eye", "time", "stime", "etime", "dur",
         "axp", "ayp",
         "sxp", "syp",
         "exp", "eyp",
         "aps", "av", "pv", "ampl",
         "xr", "yr",
         "hissx", "hissy",
         "hisex", "hisey",
         "hisax", "hisay",
         "eihsx", "eihsy",
         "eihex", "eihey",
         "eihax", "eihay",
         "hrsx", "hrsy", "hrsz",
         "hrex", "hrey", "hrez",
         "hrax", "hray", "hraz",
         "hpsx", "hpsy", "hpsz",
         "hpex", "hpey", "hpez",
         "hpax", "hpay", "hpaz"])
    
    # Filter event_data_labels for appropriate labels for each event type
    s_events_rmv_indices = np.concatenate((
        [np.where(event_data_labels=="time")[0][0]],
        np.arange(
            int(np.where(event_data_labels == "etime")[0][0]), 
            int(np.where(event_data_labels == "hissx")[0][0])
            )))
    s_events_mask = np.ones(event_data_labels.shape, dtype=bool)
    s_events_mask[s_events_rmv_indices] = 0
    s_events_keys = event_data_labels[s_events_mask].tolist()
    
    efix_rmv_notations = ["time", "sxp", "syp", "exp", "eyp", "av", "pv", "ampl"]
    efix_keys = event_data_labels[~np.isin(event_data_labels, efix_rmv_notations)].tolist()
    esacc_keys = event_data_labels[~np.isin(event_data_labels, ["time", "av"])].tolist()
    eblink_rmv_notations = ["time", "axp", "ayp", "sxp", "syp", "exp", "eyp", "aps", "av", "pv", "ampl", "xr", "yr"]
    eblink_keys = event_data_labels[~np.isin(event_data_labels, eblink_rmv_notations)].tolist()

    # Store each line in asc file as a dictionary and append to eyedata list
    with Path(asc_path).open("r", encoding="utf-8", errors="replace") as asc:
        print(f"Parsing {asc_path}")
        for raw_line in asc:
            line = raw_line.strip()
            if not line:
                continue
            entries = line.split()
            type = entries[0]
            
            if type == 'START':
                binocular = all(eye in entries for eye in ["LEFT", "RIGHT"])
                if binocular:
                    eye = " ".join([entries[2], entries[3]])
                    eyedata.append({"type": 'META', "msg": "binocular"})
                else:
                    eye = entries[2]
                    eyedata.append({"type": 'META', "msg": "monocular"})

                samples_and_events = all(t in entries for t in ["SAMPLES", "EVENTS"])
                types = " ".join([entries[-2], entries[-1]]) if samples_and_events else entries[-1]

                row = {"time": entries[1], "type": type, "eye": eye, "types": types}
                eyedata.append(row)
            elif type.isdigit(): # sample
                if binocular:
                    row = {"type": "SAMP", **dict(zip(binocular_data_labels, entries))}
                    eyedata.append(row)
                else:
                    if binocular is None and not already_said:
                        print("WARNING: Could not identify if recording was binocular or monocular! Defaulting to monocular.")
                        already_said = True
                    
                    row = {"type": "SAMP", **dict(zip(monocular_data_labels, entries))}
                    eyedata.append(row)
            elif type == "**":
                row = {"type": 'META', "msg": line[2::]}
                eyedata.append(row)
            elif type == "MSG":
                message = " ".join(entries[2::])
                row = {"time": entries[1], "type": type, "msg": message}
                eyedata.append(row)
            elif type == 'BUTTON':
                row = {"time": entries[1], "type": type, "button_num": entries[2], "state": entries[3]}
                eyedata.append(row)
            elif type == 'END':
                samples_and_events = all(t in entries for t in ["SAMPLES", "EVENTS"])
                types = " ".join([entries[2], entries[3]]) if samples_and_events else entries[2]
                row = {"time": entries[1], "type": type, "types": types, **dict(zip(["xr", "yr"], entries[-2::]))}
                eyedata.append(row)         
            elif type == 'SFIX':
                row = {"time": entries[2], "type": type, **dict(zip(s_events_keys, entries[1::]))}
                eyedata.append(row)
            elif type == 'EFIX':
                row = {"time": entries[3], "type": type, **dict(zip(efix_keys, entries[1::]))}
                eyedata.append(row)
            elif type == 'SSACC':
                row = {"time": entries[2], "type": type, **dict(zip(s_events_keys, entries[1::]))}
                eyedata.append(row)
            elif type == 'ESACC':
                row = {"time": entries[3], "type": type, **dict(zip(esacc_keys, entries[1::]))}
                eyedata.append(row)
            elif type == 'SBLINK':
                row = {"time": entries[2], "type": type, **dict(zip(s_events_keys, entries[1::]))}
                eyedata.append(row)   
            elif type == 'EBLINK':
                row = {"time": entries[3], "type": type, **dict(zip(eblink_keys, entries[1::]))}
                eyedata.append(row)
        print("done!")
    
    return pd.DataFrame(eyedata)

def transform_coords(
        data,
        res: list,
        position_cols = [
        "xp", "yp", "xpl", "ypl", "xpr", "ypr", "pex", "pey", "pelx", "pely", "perx", "pery",
        "axp", "ayp", "sxp", "syp", "exp", "eyp", "hissx", "hissy", "hisex", "hisey", "eihsx", "eihsy", "eihex", "eihey", "eihax", "eihay"
        ]
        ) -> pd.DataFrame:
    """
    Transform EyeLink position coordinate system from (0,0) being top-left and screen res being bottom-right
    to (0,0) on bottom-left and screen res on top-right 
    Args:
        data: entire DataFrame or individual position column data
        res: screen resolution of stimulus monitor
    """

    if isinstance(data, pd.DataFrame):
        cols = data.columns.intersection(position_cols)
        data[cols] = data[cols].apply(pd.to_numeric, errors="coerce")
        data[cols] = -data[cols] + float(res[1])
    elif isinstance(data, pd.Series):
        data = pd.to_numeric(data, errors="coerce")
        data = -data + float(res[1])
    else:
        data = np.asarray(data, dtype=float)
        data = -data + float(res[1])

    return data

def clean_samples(df, vars):
    samples = df[df["type"]=="SAMP"]
    
    samples[vars] = samples[vars].apply(pd.to_numeric, errors="coerce")
    cleaned_samples = samples.dropna(subset=["time"] + vars)
    cleaned_samples[vars] = cleaned_samples[vars].astype(float).to_numpy()

    return cleaned_samples

def get_asc_paths(experiments):
    asc_paths = []
    
    if isinstance(experiments, str):
        experiments = [experiments]

    for e in experiments:
        asc_paths.extend(Path(e).rglob('*.asc'))

    return asc_paths

def screenpix2cm(x, y, screen_diagonal_inches=27, viewing_distance_cm=60,
                 resolution=(1920, 1080), transformed=True):
    """Return centered x/y and viewing-depth z in cm for a full-screen 16:9 display.

    Positive x points right, positive y up, and positive z toward the screen.
    transformed=True expects the current transform_coords() output;
    use False for raw EyeLink pixels. Input arrays are not modified.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    width_px, height_px = resolution
    dimensions = np.asarray([width_px, height_px, screen_diagonal_inches, viewing_distance_cm])
    if not np.isfinite(dimensions).all() or np.any(dimensions <= 0):
        raise ValueError("Display dimensions and viewing distance must be finite and positive")
    if transformed:
        # Undo current transform_coords(), which flips BOTH axes using height.
        x = height_px - x
        y = height_px - y
    diagonal_cm = screen_diagonal_inches * 2.54
    x_cm = (x - width_px / 2) * (diagonal_cm * 16 / np.hypot(16, 9)) / width_px
    y_cm = (height_px / 2 - y) * (diagonal_cm * 9 / np.hypot(16, 9)) / height_px
    z_cm = np.full_like(x_cm, viewing_distance_cm)
    return x_cm, y_cm, z_cm

# Data preparation functions
def prepare_eyelink(df, duration=40.0):
    """
    Go from a large amount of EyeLink data --> smaller amount of relevant data for analysis.
    Only takes data from one subject at a time.
    Args:
        df (pd.DataFrame): df containing eyelink data from parsed asc files
    Returns:
        dictionary containing relevant sample data extracted from `df`, all of which 
        is adjusted to only include data when stimulus was presented
            - t: time of each data sample, seconds
            - x: eye movements in the x direction, screen position coordinates
            - y: eye movements in the y direction, screen position coordinates
            - z: eye movements in the z direction, screen position coordinates
            - yv: vertical eye movement velocity based on x,y screen pixel position, deg/seconds
    """
    try:  
        vars = ["xpl", "ypl", "yvl"]
        cleaned_samples = clean_samples(df, vars)
    except:
        vars = ["xp", "yp", "yv"]
        cleaned_samples = clean_samples(df, vars)
    
    unsliced_t = helpers.to_seconds(cleaned_samples["time"])
    true_start_time = unsliced_t[-1] - duration # true stimulus start time based on stimulus duration (40s)
    mask = unsliced_t >= true_start_time
    
    t = unsliced_t[mask]
    x = cleaned_samples[vars[0]].to_numpy()[mask]
    y = cleaned_samples[vars[1]].to_numpy()[mask]
    yv = cleaned_samples[vars[2]].to_numpy()[mask] # based on x,y screen *pixel* position

    x, y, z = screenpix2cm(x, y)


    return {
        # "title" has to be prepended in a later cell
        # "blink_spans": (filter_blinks(df, return_spans=True) - float(cleaned_samples["time"].iloc[0])) / 1000,
        "t": t,
        "x": x,
        "y": y,
        "z": z,
        "yv": yv
        }

def prepare_vr(rotatedGaze, gazeTime):
    """
    Only takes data from one subject at a time
    Args:
        rotatedGaze: file path for rotatedGaze.txt
        gazeTime: file path for gazeTime.txt
    Returns:
        dictionary containing relevant sample data extracted from rotatedGaze.txt and gazeTime.txt files
            - title: currently parent directory of data files
            - t: eyeTimes loaded from gazeTime.txt file path
            - x: eye movements in the x direction
            - y: eye movements in the y direction
            - z: eye movements in the z direction
    """
    
    # Read each "(x, y, z)" line into a row.
    with open(rotatedGaze) as f:
        eyeTrace = np.loadtxt(
            (line.strip().strip("()") for line in f if line.strip()),
            delimiter=",",
            ndmin=2,
        )

    eyeTimes = np.loadtxt(gazeTime, ndmin=1)  # seconds
    xs, ys, zs = eyeTrace.T

    if len(eyeTimes) != len(eyeTrace):
        raise ValueError(f"Gaze/time sample counts differ for {rotatedGaze}")


    return {
        "title": Path(rotatedGaze).parent,
        "t": eyeTimes,
        "x": xs,
        "y": ys,
        "z": zs,
    }