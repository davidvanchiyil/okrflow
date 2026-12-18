# Third-party imports
import okrflow.helpers as helpers
import pandas as pd
import numpy as np
from scipy.signal import savgol_filter, find_peaks
from scipy.stats import linregress


def gaze_direction(x, y, z):
    r = np.sqrt(x**2 + y**2 + z**2)
    azimuth = np.atan2(x,z)
    elevation = np.asin(y/r)

    azimuth[np.isnan(azimuth)] = 0
    elevation[np.isnan(elevation)] = 0
    r[np.isnan(r)] = 0
    
    return azimuth, elevation, r

def mad_threshold(signal, k):
    '''Filter out large deviations from 1D signal using Median Absolute Deviation (MAD) thresholding'''
    median = np.median(signal)
    mad = np.median(np.abs(signal - median))
    threshold = k * mad
    mask = np.abs(signal - median) > threshold

    return mask, threshold

def calculate_eye_position(elevations, invalid_intervals, saccades, smooth=True):
    vertical_velocity = np.diff(elevations)
    vertical_velocity[invalid_intervals] = 0
    if smooth:
        smoothed = pd.Series(vertical_velocity).rolling(
            window=3, center=True, min_periods=1
        ).mean().to_numpy()

        filtered = smoothed.copy()
    else:
        filtered = vertical_velocity.copy()
    
    filtered[saccades | invalid_intervals] = 0
    position = np.r_[0.0, np.cumsum(filtered)]

    return position

# Saccade filtration functions, blind to data source (Eyelink vs VR)

def smoothed_vertical_velocity_filter(result: dict, max_velocity=80) -> dict:
    '''
    Filter saccades by thresholding vertical elevation displacements faster than threshold (`max_velocity`).
    Based on `/Box-Box/Dunn Lab/Users/Rigs/Human Behavior/USH2A/Analysis/inExperiment_unidirectional (scott.harris@ucsf.edu).mlx`
    Args:
        result: Output from raw data preparation functions. At a minimum, it should contain a title, time, and x,y,z eye movements. Only takes one subject's gaze data at a time.
        max_velocity: degrees/second, used to determine `saccades`
    Returns:
        dictionary of all local variables computed in this function (e.g. `elevations`, `saccades`, `position`, `slow_phase`, etc.).
        Keys are the same as their corresponding variable name
    '''
    if isinstance(result, dict):
        result = [result]
    
    for data in result:
        title = data["title"]
        t = data["t"]
        x = data["x"]
        y = data["y"]
        z = data["z"]
        yv = data["yv"] if "yv" in data else None
        
        frame_time = np.diff(t)
        sampling_frequency = 1 / np.median(frame_time) # Hz

        valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
        valid &= (x != 0) | (y != 0) | (z != 0)
        azimuth = np.full_like(t, np.nan)
        elevations = np.full_like(t, np.nan)
        az_rad, el_rad, _ = gaze_direction(x[valid], y[valid], z[valid])
        azimuth[valid] = np.rad2deg(az_rad)
        elevations[valid] = np.rad2deg(el_rad)

        invalid_intervals = ~(valid[:-1] & valid[1:])
        vertical_velocity = np.diff(elevations)
        vertical_velocity[invalid_intervals] = 0
        smoothed = pd.Series(vertical_velocity).rolling(
            window=3, center=True, min_periods=1
        ).mean().to_numpy()
        frame_rate = 1 / np.mean(frame_time)
        saccades = np.abs(smoothed) > max_velocity / frame_rate
        position = calculate_eye_position(elevations, invalid_intervals, saccades)
        slow_phase = ~np.r_[saccades, False]
        
        
        # Extra variables
        vels_per_frame = smoothed * frame_rate
        calculated_yv = np.r_[np.nan, smoothed * frame_rate]
        t_saccades = t[1::][saccades]

    return locals()

def total_velocity_filter(result, max_velocity=80):
    """
    Filter saccades by removing total displacements (both vertical and horizontal eye movements) exceeding the speed threshold (`max_velocity`).
    Based on `/Box-Box/Dunn Lab/Users/Rigs/Human Behavior/USH2A/Analysis/inExperiment_unidirectional.mlx`
    Args:
        result: Output from raw data preparation functions. At a minimum, it should contain a title, time, and x,y,z eye movements. Only takes one subject's gaze data at a time.
        max_velocity: degrees/second, used to determine `saccades`
    Returns:
        dictionary of all local variables computed in this function (e.g. `elevations`, `saccades`, `position`, `slow_phase`, etc.).
        Keys are the same as their corresponding variable name
    """
    if isinstance(result, dict):
        result = [result]

    for data in result:
        title = data["title"]
        t = data["t"]
        x = data["x"]
        y = data["y"]
        z = data["z"]
        yv = data["yv"] if "yv" in data else None

        az_rad, el_rad, _ = gaze_direction(x, y, z)
        azimuth = np.rad2deg(az_rad)
        elevations = np.rad2deg(el_rad)
        frame_time = np.diff(t)
        azimuth_displacements = np.diff(azimuth)
        elevation_displacements = np.diff(elevations)
        vels_per_frame = np.sqrt(
            azimuth_displacements**2 + elevation_displacements**2
        ) / frame_time
        saccades = vels_per_frame > max_velocity
        calculated_yv = np.r_[np.nan, elevation_displacements / frame_time]

        azimuth_displacements[saccades] = 0
        elevation_displacements[saccades] = 0
        azimuth_noSaccades = np.r_[0.0, np.cumsum(azimuth_displacements)]
        position = np.r_[0.0, np.cumsum(elevation_displacements)]
        t_saccades = t[1:][saccades]

    return locals()

def displacement_mad_filter(result, savgol_window_len_seconds=0.025, k=8):
    '''
    Filter vertical elevations displacements greater than velocity threshold determined by MAD thresholding of vertical elevations displacements.
    Args:
        result: Output from raw data preparation functions. At a minimum, it should contain a title, time, and x,y,z eye movements. Only takes one subject's gaze data at a time.
        savgol_window_len_seconds: time window for Savitsky-Golay filter, argument for `savgol_filter()`
        k: multiplier for MAD thresholding, argument for `mad_threshold()`
    Returns:
        dictionary of all local variables computed in this function (e.g. `elevations`, `saccades`, `position`, `slow_phase`, etc.).
        Keys are the same as their corresponding variable name
    '''
    if isinstance(result, dict):
        result = [result]
    
    for data in result:
        title = data["title"]
        t = data["t"]
        x = data["x"]
        y = data["y"]
        z = data["z"]
        yv = data["yv"] if "yv" in data else None
        
        frame_time = np.diff(t)
        sampling_frequency = 1 / np.median(frame_time) # Hz

        valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
        valid &= (x != 0) | (y != 0) | (z != 0)

        azimuth = np.full_like(t, np.nan)
        elevations = np.full_like(t, np.nan)
        az_rad, el_rad, _ = gaze_direction(x[valid], y[valid], z[valid])
        azimuth[valid] = np.rad2deg(az_rad)
        elevations[valid] = np.rad2deg(el_rad)

        blinks, _ = mad_threshold(elevations, k)
        valid_samples = valid & ~blinks

        interpolated_elevations = np.interp(t, t[valid_samples], elevations[valid_samples])
        win_len = helpers.round_to_nearest_odd(savgol_window_len_seconds * sampling_frequency)
        smoothed_elevations = savgol_filter(interpolated_elevations, window_length=win_len, polyorder=1)
        smoothed_elevations[~valid_samples] = np.nan

        invalid_intervals = ~(valid_samples[:-1] & valid_samples[1:])
        vertical_velocity = np.diff(smoothed_elevations)
        vertical_velocity[invalid_intervals] = 0
        smoothed = pd.Series(vertical_velocity).rolling(
            window=3, center=True, min_periods=1
        ).mean().to_numpy()
        frame_rate = 1 / np.mean(frame_time)
        _, threshold = mad_threshold(smoothed, k)
        saccades = np.abs(smoothed) > threshold
        position = calculate_eye_position(elevations, invalid_intervals, saccades)
        slow_phase = ~np.r_[saccades, False] & ~blinks
        
        # Extra variables
        position_no_mov_mean = calculate_eye_position(elevations, invalid_intervals, saccades, smooth=False)
        savgol_filtered_position = calculate_eye_position(smoothed_elevations, invalid_intervals, saccades)
        savgol_filtered_position_no_mov_mean = calculate_eye_position(smoothed_elevations, invalid_intervals, saccades, smooth=False)
        vels_per_frame = smoothed * frame_rate
        calculated_yv = np.r_[np.nan, smoothed * frame_rate]
        t_saccades = t[1::][saccades]

    return locals()

def segment_slow_phase(vars: dict, threshold=100, r_thresh=0.7):
    """
    Apply linear regression to all data between saccades/blinks provided it is above a certain threshold
    Args:
        vars: output from saccade filtration functions. At a minimum should include `t`, `elevations`, `slow_phase`
        threshold: minimum number of data points for segment to count, will vary based on sampling frequency of eye-tracking method
        r_thresh: filter slow phase linear fits below this Pearson correlation coefficient (r) value threshold. Acts as quality control to avoid slow phase analysis on data that don't resemble OKR slow phase
    Returns:
        dictionary of analyzed slow phase segment data
            - segments: tuple of x,y for linear regression line of each slow phase segment, used for plotting
            - fits: list of `scipy.stats.linregress` outputs for each slow phase segment
    """
    
    els = vars["elevations"]
    t = vars["t"]
    invalid = ~vars["slow_phase"]
    idx = np.r_[0, np.flatnonzero(invalid), len(invalid)]

    segments = []
    fits = []
    for i in range(len(idx)-1):
        start = idx[i]
        end = idx[i + 1]
        els_seg = els[start:end]
        t_seg = t[start:end]
        
        if len(t_seg) < threshold: continue
        fit = linregress(t_seg, els_seg)
        x = np.asarray([t_seg.min(), t_seg.max()])
        y = fit.slope * x + fit.intercept

        if fit.rvalue < r_thresh: continue

        segments.append((x,y))
        fits.append(fit)

    return {"segments": segments, "fits": fits}