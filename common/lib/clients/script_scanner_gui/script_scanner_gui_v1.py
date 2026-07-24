#!/usr/bin/env python
# -*- coding:utf-8 -*-
import ast
import copy
import os

try:
    import ConfigParser
except ImportError:
    import configparser as ConfigParser

from PyQt5.QtWidgets import (QFileDialog, QHBoxLayout, QInputDialog,
                             QMessageBox, QPushButton, QVBoxLayout, QWidget)
from twisted.internet.defer import inlineCallbacks, returnValue

from scripting_widget import scripting_widget
from script_scanner_gui import script_scanner_gui as base_script_scanner_gui
from tree_view.Controllers import ParametersEditor

try:
    text_type = unicode
except NameError:
    text_type = str

try:
    string_types = (basestring,)
except NameError:
    string_types = (str,)

try:
    xrange
except NameError:
    xrange = range


class script_scanner_gui_v1(base_script_scanner_gui):

    DEFAULT_PARAMETER_FOLDER = r'C:\Data\2026.dir\07.dir\2026_07_08.dir'
    MICROWAVE_USE_138_PARAMETER = ('MicrowaveRabiFlop', 'Use_138')
    MICROWAVE_USE_138_OPTIONS = ['0', '1']

    def setupWidgets(self):
        self.scripting_widget = scripting_widget(self.reactor, self)
        self.ParametersEditor = ParametersEditor(self.reactor)
        self.load_parameters_button = QPushButton('Load Parameters From Folder')
        self.load_parameters_button.setToolTip(
            'Load ParameterVault settings from a Data Vault .ini file')
        self.last_parameter_folder = self.DEFAULT_PARAMETER_FOLDER

        parameter_controls = QHBoxLayout()
        parameter_controls.addWidget(self.load_parameters_button)
        parameter_controls.addStretch()

        parameter_layout = QVBoxLayout()
        parameter_layout.addLayout(parameter_controls)
        parameter_layout.addWidget(self.ParametersEditor)

        parameter_widget = QWidget()
        parameter_widget.setLayout(parameter_layout)

        layout = QHBoxLayout()
        layout.addWidget(self.scripting_widget)
        layout.addWidget(parameter_widget)
        self.setLayout(layout)
        self.setWindowTitle('Script Scanner Gui v1')

    def connect_layouts(self):
        super(script_scanner_gui_v1, self).connect_layouts()
        self.load_parameters_button.pressed.connect(
            self.on_load_parameters_from_folder)

    @inlineCallbacks
    def populateParameters(self):
        yield self.ensure_microwave_use_138_options()
        yield super(script_scanner_gui_v1, self).populateParameters()

    @inlineCallbacks
    def ensure_microwave_use_138_options(self):
        collection, parameter_name = self.MICROWAVE_USE_138_PARAMETER
        pv = yield self.cxn.get_server('ParameterVault')
        parameter_exists = True
        try:
            full_info = yield pv.get_parameter(collection, parameter_name,
                                               False, context=self.context)
        except Exception:
            parameter_exists = False
            full_info = ('selection_simple',
                         ('0', list(self.MICROWAVE_USE_138_OPTIONS)))
        else:
            full_info = self._use_138_with_numeric_options(full_info)

        try:
            if parameter_exists:
                yield pv.set_parameter(collection, parameter_name, full_info,
                                       True, context=self.context)
            else:
                registry = self.cxn.cxn.registry
                yield registry.cd(['', 'Servers', 'Parameter Vault',
                                   collection], True)
                yield registry.set(parameter_name, full_info)
                yield pv.reload_parameters(context=self.context)
        except Exception as e:
            print('Could not update {0}.{1}: {2}'.format(
                collection, parameter_name, e))

    @inlineCallbacks
    def on_load_parameters_from_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, 'Load Parameters From Folder', self.last_parameter_folder,
            QFileDialog.ShowDirsOnly)
        folder = self._to_text(folder)
        if not folder:
            return
        self.last_parameter_folder = folder

        try:
            candidates = self._find_parameter_ini_files(folder)
        except Exception as e:
            self.displayError('Could not read parameter folder:\n{0}'.format(e))
            return

        if not candidates:
            self.displayError('No .ini files with parameters were found in:\n{0}'.format(folder))
            return

        ini_path = candidates[0]['path']
        if len(candidates) > 1:
            labels = []
            paths_by_label = {}
            for candidate in candidates:
                label = '{0} ({1} parameters)'.format(
                    candidate['name'], candidate['parameter_count'])
                labels.append(label)
                paths_by_label[label] = candidate['path']
            choice, accepted = QInputDialog.getItem(
                self, 'Choose Parameter File',
                'Select a Data Vault .ini file:', labels, 0, False)
            if not accepted:
                return
            ini_path = paths_by_label[self._to_text(choice)]

        result = yield self.load_parameters_from_ini(ini_path)
        self._show_load_result(result)

    @inlineCallbacks
    def load_parameters_from_ini(self, ini_path):
        parameters = self._read_parameter_ini(ini_path)
        pv = yield self.cxn.get_server('ParameterVault')
        loaded = []
        skipped = []
        failed = []

        for label, value in parameters:
            if '.' not in label:
                skipped.append('{0}: missing collection name'.format(label))
                continue
            collection, parameter_name = label.split('.', 1)
            try:
                full_info = yield pv.get_parameter(
                    collection, parameter_name, False, context=self.context)
            except Exception:
                skipped.append('{0}: not found in ParameterVault'.format(label))
                continue

            try:
                new_full_info = self._full_info_with_loaded_value(
                    full_info, value)
                yield pv.set_parameter(collection, parameter_name,
                                       new_full_info, True,
                                       context=self.context)
                refreshed = yield pv.get_parameter(
                    collection, parameter_name, False, context=self.context)
                try:
                    self.ParametersEditor.set_parameter(
                        collection, parameter_name, refreshed)
                except KeyError:
                    pass
                loaded.append(label)
            except self.Error as e:
                failed.append('{0}: {1}'.format(label, e.msg))
            except Exception as e:
                failed.append('{0}: {1}'.format(label, e))

        returnValue({
            'path': ini_path,
            'total': len(parameters),
            'loaded': loaded,
            'skipped': skipped,
            'failed': failed,
        })

    def _find_parameter_ini_files(self, folder):
        candidates = []
        for name in os.listdir(folder):
            if not name.lower().endswith('.ini'):
                continue
            path = os.path.join(folder, name)
            try:
                parameter_count = len(self._read_parameter_ini(path))
            except Exception:
                continue
            if parameter_count:
                candidates.append({
                    'name': name,
                    'path': path,
                    'parameter_count': parameter_count,
                    'mtime': os.path.getmtime(path),
                })
        candidates.sort(key=lambda item: item['mtime'], reverse=True)
        return candidates

    def _read_parameter_ini(self, ini_path):
        parser = ConfigParser.RawConfigParser()
        parser.read(ini_path)
        if not parser.has_section('General'):
            return []

        if parser.has_option('General', 'Parameters'):
            parameter_count = parser.getint('General', 'Parameters')
            sections = ['Parameter {0}'.format(i)
                        for i in xrange(1, parameter_count + 1)]
        else:
            sections = [section for section in parser.sections()
                        if section.lower().startswith('parameter ')]

        parameters = []
        for section in sections:
            if not parser.has_section(section):
                continue
            if not parser.has_option(section, 'Label'):
                continue
            if not parser.has_option(section, 'Data'):
                continue
            label = parser.get(section, 'Label')
            data_text = parser.get(section, 'Data')
            parameters.append((label, self._parse_labrad_data(data_text)))
        return parameters

    def _parse_labrad_data(self, data_text):
        try:
            from labrad import types as labrad_types
            return labrad_types.evalLRData(data_text)
        except Exception:
            try:
                return ast.literal_eval(data_text)
            except Exception:
                return data_text

    def _full_info_with_loaded_value(self, full_info, value):
        parameter_type, info = full_info
        info = self._safe_copy(info)

        if parameter_type in ('parameter', 'duration_bandwidth'):
            info[2] = self._coerce_like_existing(value, info[2])
            info[0], info[1] = self._expanded_bounds(info[0], info[1],
                                                     info[2])
            return (parameter_type, info)

        if parameter_type == 'bool':
            return (parameter_type, self._coerce_bool(value))

        if parameter_type == 'string':
            return (parameter_type, self._to_text(value))

        if parameter_type == 'selection_simple':
            selected, options = info
            return (parameter_type,
                    (self._coerce_option_value(value, options), options))

        if parameter_type == 'line_selection':
            selected, options = info
            keys = dict(options).keys()
            return (parameter_type,
                    (self._coerce_option_value(value, keys), options))

        if parameter_type == 'scan':
            if not isinstance(value, (list, tuple)) or len(value) != 3:
                raise ValueError('scan value must be (start, stop, steps)')
            limit_info, scan_info = info
            start = self._coerce_like_existing(value[0], scan_info[0])
            stop = self._coerce_like_existing(value[1], scan_info[1])
            steps = int(value[2])
            limit_info[0], limit_info[1] = self._expanded_bounds(
                limit_info[0], limit_info[1], start)
            limit_info[0], limit_info[1] = self._expanded_bounds(
                limit_info[0], limit_info[1], stop)
            return (parameter_type, (limit_info, (start, stop, steps)))

        if parameter_type == 'sideband_selection':
            if not isinstance(value, (list, tuple)) or len(value) != 4:
                raise ValueError('sideband value must have 4 entries')
            return (parameter_type, list(value))

        if parameter_type == 'spectrum_sensitivity':
            if not isinstance(value, (list, tuple)) or len(value) != 4:
                raise ValueError('spectrum sensitivity value must have 4 entries')
            return (parameter_type, tuple(value))

        if parameter_type == 'event':
            if not isinstance(value, (list, tuple)) or len(value) != 5:
                raise ValueError('event value must have 5 entries')
            return (parameter_type, tuple(value))

        raise ValueError('unsupported parameter type {0}'.format(parameter_type))

    def _safe_copy(self, value):
        try:
            return copy.deepcopy(value)
        except Exception:
            if isinstance(value, list):
                return list(value)
            if isinstance(value, tuple):
                return tuple(value)
            return value

    def _coerce_like_existing(self, value, existing):
        if hasattr(existing, 'units') and not hasattr(value, 'units'):
            return self.WithUnit(float(value), existing.units)
        if isinstance(existing, bool):
            return self._coerce_bool(value)
        if isinstance(existing, int) and not isinstance(existing, bool):
            try:
                return int(value)
            except Exception:
                return value
        if isinstance(existing, float):
            try:
                return float(value)
            except Exception:
                return value
        return value

    def _coerce_bool(self, value):
        if isinstance(value, bool):
            return value
        if isinstance(value, string_types):
            value = value.strip().strip('"\'').lower()
            return value in ('true', '1', 'yes', 'on')
        return bool(value)

    def _coerce_option_value(self, value, options):
        if value in options:
            return value
        value_text = self._to_text(value)
        for option in options:
            if self._to_text(option) == value_text:
                return option
        return value_text

    def _use_138_with_numeric_options(self, full_info):
        parameter_type, info = full_info
        if parameter_type != 'selection_simple':
            return full_info

        selected, options = info
        selected = self._to_text(selected)
        if selected == 'use channel 2 and 3':
            selected = '1'
        if selected not in self.MICROWAVE_USE_138_OPTIONS:
            selected = '0'

        return (parameter_type, (selected,
                                 list(self.MICROWAVE_USE_138_OPTIONS)))

    def _expanded_bounds(self, lower, upper, value):
        if value < lower:
            lower = value
        if value > upper:
            upper = value
        return lower, upper

    def _show_load_result(self, result):
        message = [
            'Loaded {0} of {1} parameters from:'.format(
                len(result['loaded']), result['total']),
            result['path'],
        ]
        if result['skipped']:
            message.append('')
            message.append('Skipped: {0}'.format(len(result['skipped'])))
        if result['failed']:
            message.append('')
            message.append('Failed: {0}'.format(len(result['failed'])))
            message.extend(result['failed'][:10])
            if len(result['failed']) > 10:
                message.append('...')
        QMessageBox.information(self, 'Loaded Parameters', '\n'.join(message))

    def _to_text(self, value):
        return text_type(value)


script_scanner_gui = script_scanner_gui_v1


if __name__ == "__main__":
    import sys

    from PyQt5.QtWidgets import QApplication

    app = QApplication(sys.argv)
    import qt5reactor
    qt5reactor.install()
    from twisted.internet import reactor

    gui = script_scanner_gui_v1(reactor)
    gui.show()
    reactor.run()
